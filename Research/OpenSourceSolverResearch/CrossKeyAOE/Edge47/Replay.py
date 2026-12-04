"""Directed replay of the complete pinned (3,12):B / least-present 47 exponent split."""
from collections import defaultdict
from functools import cache
from pathlib import Path
import argparse
import json
import sys
import time

V22 = Path(__file__).resolve().parents[3] / 'ProofTreeV22'
sys.path.insert(0, str(V22))
from RoadB import verify_partition
from RoadBChildren import P, CAP_PRIME, HORIZON, GAP, WANT, _menu
from Verify import (JOINT_DEN as DEN, LN2, _arithmetic, _floor_log, _joint_logs,
                    _local_checker, _log_bounds, _prime, _sieve, _split, _vp)

Q = 47
# Discovery: bounded local factorint. Replay trusts only deterministic
# uint64 primality and direct divisibility, not this list's completeness.
EXTRA = {10:(134707,398959160491), 12:(14050609,71265169),
         16:(7550870927,2127357527), 28:(368592716837,), 30:(95791,),
         36:(149333,385837), 40:(122099,336857,5223388931)}

def sigma(q,a):
    return (q**(a+1)-1)//(q-1)

def replay(*, probe42=False, cpu_deadline=None, proof=None):
    if not __debug__:
        raise ValueError('replay needs assertions; do not use -O')
    B, states, qs, partition_margin = verify_partition()
    root, child = states[0], states[qs.index(Q)]
    ar = _arithmetic(child)
    assert ar == _arithmetic(root) and not ar.conflict
    assert child.exact == ((3,12),(P,108),(CAP_PRIME,1)) and child.euler
    assert child.present == {Q} and child.ban == {5,7,11,13,17,19,23,29,31,37,41,43}
    cap, head = B//ar.x, B//(ar.x*ar.d)
    zero = child.ban | {CAP_PRIME}
    top = _vp(ar.d,Q)[0] + _floor_log(head,Q)
    assert _vp(ar.d,Q)[0] == 0 and top <= _floor_log(cap,Q)
    even = list(range(2,top+1,2))
    assert [dict(s.exact)[Q] for s in _split(child,ar,Q,B)] == even
    rejects, legal = {}, []
    pval = {}
    for a in even:
        s = sigma(Q,a)
        banned = sorted(z for z in zero if s%z == 0)
        j,_ = _vp(s,P)
        v,_ = _vp(s,3)
        assert v == 0
        assert (37 in banned) == ((a+1)%3 == 0)
        if banned or j>GAP:
            rejects[a] = banned or [P]
        else:
            legal.append(a)
            pval[a] = j
    assert sigma(Q,2) == 37*61
    need = _log_bounds(2*ar.x,ar.sigma)[0]
    budget = _log_bounds(cap,P**(2*GAP))[1]
    up = _log_bounds(P,1)[1]
    mm = (DEN*_joint_logs(HORIZON+1)[1]+LN2[0]-1)//LN2[0]
    base, tail = _menu(B,root,ar,qs)
    lte = _local_checker('LTESupply')
    orders = {z:lte._orders(z-1) for z in zero | {P}}
    def order(q,z):
        return z if q%z == 1 else next((d for d in orders[z] if d>1 and d%2 and pow(q,d,z)==1),2)
    def valuations(q, stop):
        d = order(q,P)
        j, mod = 0,P
        if d%2 and d<=stop+1:
            while j<=GAP and pow(q,d,mod)==1:
                j += 1
                mod *= P
        return d,j

    rows = {}
    for q,(ub,cl) in base.items():
        if q in child.ban:
            continue
        if q>2000:
            rows[q] = [(v,c,ub,0) for (v,k),c in cl.items() if k>=qs.index(Q)]
            continue
        limit = min(_floor_log(cap,q),_vp(ar.d,q)[0]+_floor_log(head,q))
        blocked = [order(q,z) for z in zero]
        d,j = valuations(q,limit)
        lq = _joint_logs(q)[0]
        explicit, compressed = [],{}
        for a in range(2,limit+1,2):
            n=a+1
            if any(n%o==0 for o in blocked):
                continue
            w = j if n%d==0 else 0
            v = _vp(n,3)[0] if q%3==1 else 0
            if w>GAP or v>WANT:
                continue
            cost = a*lq-2*w*up
            if q==Q or a<64:
                x=q**a
                u=_log_bounds(q*x-1,(q-1)*x)[1] if a<=10 else ub
                explicit.append((v,cost,u,a))
                if q==Q:
                    assert a in pval and pval[a]==w
            else:
                compressed[v] = min(compressed.get(v,cost),cost)
        rows[q] = explicit + [(v,c,ub,0) for v,c in compressed.items()]
    assert [a for _,_,_,a in rows[Q]] == legal

    trial = _sieve(60000)
    @cache
    def factors(q,a):
        # Certified partial factorization only. An unproved cofactor never contributes.
        n = sigma(q,a)
        out = {}
        for f in EXTRA.get(a,()) if q==Q else ():
            assert f < 2**64 and _prime(f) and n%f==0
            out[f],n = _vp(n,f)
        for f in trial:
            if f*f>n:
                break
            if n%f==0:
                out[f],n = _vp(n,f)
        if 1<n<2**64 and _prime(n):
            out[n] = 1
        return out

    @cache
    def receiver(f):
        if f==Q or f in zero or f in dict(child.exact) or f in tail:
            return None
        assert f<2**64 and _prime(f) and _floor_log(cap,5)+1<P
        _,j=valuations(f,_floor_log(cap,f))
        return None if j else _joint_logs(f)

    @cache
    def admissible(f,n):
        a = n+n%2
        for _ in range(20):
            s = sigma(f,a)
            if all(s%z for z in zero):
                return a,True
            a += 2
        return a,False # all smaller even heights have still been excluded

    def evaluate(mu,eta,hop):
        assert mu>=mm and eta<=0
        options,targets = {},defaultdict(set)
        for q,recs in rows.items():
            keep=[]
            for v,c,u,a in recs:
                w = DEN*(u+eta*v)-mu*c
                if q!=Q and w<=0:
                    continue
                fs={f:n for f,n in factors(q,a).items() if receiver(f) is not None} if hop and 0<a<64 else {}
                keep.append((w,fs,a))
            if keep:
                options[q]=keep
        for q,recs in options.items():
            for _,fs,_ in recs:
                for f in tuple(fs):
                    lo,hi = receiver(f)
                    if f in options or 2*mu*lo<=DEN*hi:
                        del fs[f]
                    else:
                        targets[f].add(q)
        used=set()
        second={}
        if hop==2:
            for f,senders in sorted(targets.items()):
                if len(senders)!=1:
                    continue
                q,=senders
                counts={fs[f] for _,fs,_ in options[q] if f in fs}
                lo,_=receiver(f)
                choices={}
                for n in counts:
                    a, valid=admissible(f,n)
                    if not valid or a>10:
                        continue
                    for g,k in factors(f,a).items():
                        if g in used or g in targets or g in options or receiver(g) is None:
                            continue
                        lg,ug=receiver(g)
                        r=min(2*mu*lo, (k+k%2)*mu*lg-DEN*ug)
                        if r>0:
                            choices[n,g]=r
                if choices:
                    g=max({g for _,g in choices},key=lambda g:(sum(choices.get((n,g),0) for n in counts),-g))
                    used.add(g)
                    second[f]={n:choices.get((n,g),0) for n in counts}
        def price(f,n):
            lo,hi=receiver(f)
            if len(targets[f])==1:
                a,_=admissible(f,n)
                return a*mu*lo-DEN*hi+second.get(f,{}).get(n,0)
            return n*(mu*lo-(DEN*hi+1)//2)
        scored={q:[(a,w-sum(price(f,n) for f,n in fs.items())) for w,fs,a in recs]
                for q,recs in options.items()}
        optional={q:max(0,*(w for _,w in recs)) for q,recs in scored.items() if q!=Q}
        lhs=DEN*(need+eta*WANT)-mu*budget-sum(optional.values())
        margins={a:lhs-w for a,w in scored[Q]}
        if hop==2:
            # Exact branch 47^a: any detected divisor must be present at
            # height at least its output valuation. For receivers already
            # counted among positive options, restrict their existing maximum
            # rather than charging a second price against the same receiver.
            for a,old in margins.items():
                if old>0 or a>=64:
                    continue
                for f,n in factors(Q,a).items():
                    if f not in optional:
                        continue
                    # Height 0 represents a compressed class; keep it. Zero
                    # gain also bounds any discarded nonpositive option.
                    cap=max([0]+[w for b,w in scored[f] if b==0 or b>=n])
                    margins[a]+=optional[f]-cap
        return margins

    def runs(vals,hop):
        best={a:None for a in legal}
        for mu,eta in vals:
            for a,m in evaluate(mu,eta,hop).items():
                if best[a] is None or m>best[a][0]:
                    best[a]=(m,mu,eta)
        return best
    def verify_witnesses():
        assert set(proof['hop']) == {'0', '1', '2'}
        for hop in (0, 1, 2):
            rows_cert = proof['hop'][str(hop)]['all_witnesses']
            assert set(rows_cert) == {str(a) for a in legal}
            combinations = defaultdict(list)
            for a in legal:
                expected, mu, eta = rows_cert[str(a)]
                assert all(type(v) is int for v in (expected, mu, eta))
                assert mm <= mu <= 3300 and -2_000_000_000 <= eta <= 0
                combinations[mu, eta].append((a, expected))
            best = {}
            for (mu, eta), expected_rows in combinations.items():
                margins = evaluate(mu, eta, hop)
                for a, expected in expected_rows:
                    assert margins[a] == expected, (a, hop, expected, margins[a])
                    best[a] = (expected, mu, eta)
            yield hop, best

    grid=[(m,e) for m in (1211,1352,1551,1611,1651,1691,1731,1771,1850,2000)
          for e in (0,-200000000,-800000000,-1400000000,-1600000000,-2000000000)]
    grid=[(m,e) for m,e in grid if m>=mm]
    if probe42:
        assert 42 in legal
        best = None
        n_probes = 0
        baseline = evaluate(2000,0,2)[42]
        assert baseline == -8576944892429104
        for mu in range(2025,3301,25):
            for eta in (0,-25_000_000,-75_000_000):
                if cpu_deadline is not None and time.process_time() >= cpu_deadline:
                    return {'baseline':baseline,'best':best,'probes':n_probes,'budget_stop':True}
                item = (evaluate(mu,eta,2)[42],mu,eta)
                n_probes += 1
                if best is None or item>best:
                    best = item
        return {'baseline':baseline,'best':best,'probes':n_probes,'budget_stop':False}
    report={}
    all_hops = verify_witnesses() if proof is not None else ((hop, runs(grid, hop)) for hop in (0, 1, 2))
    for hop, best in all_hops:
        unresolved=[a for a in legal if best[a][0]<=0]
        report[hop]={'closed':len(legal)-len(unresolved),'unresolved':unresolved,
                     'small':{a:best[a] for a in legal if a<=26},
                     'lowest_positive':min((m,a,mu,eta) for a,(m,mu,eta) in best.items() if m>0),
                     'all_witnesses':best}
    return {'partition_margin':partition_margin,'tail':sorted(tail),'minimum_mu':mm,
            'top':top,'even':len(even),'banned37':sum(37 in zs for zs in rejects.values()),
            'zero_or_overflow_rejects':len(rejects),'legal':len(legal),'positive_P_val':{a:j for a,j in pval.items() if j},
            'hop':report}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--full',action='store_true',help='include all directed per-exponent witnesses')
    parser.add_argument('--probe42',action='store_true',help='scan additional a=42 weights only')
    args=parser.parse_args()
    t=time.process_time()
    proof = None if args.probe42 else json.loads(Path(__file__).with_name('Certificate.json').read_bytes())
    result=replay(probe42=args.probe42,cpu_deadline=t+23 if args.probe42 else None, proof=proof)
    if proof is not None and json.loads(json.dumps(result)) != proof:
        raise SystemExit('frozen report differs from replay')
    if not (args.full or args.probe42):
        for view in result['hop'].values():
            del view['all_witnesses']
    print(json.dumps(result,indent=2))
    print('CPU seconds:', round(time.process_time()-t,3),file=sys.stderr)
