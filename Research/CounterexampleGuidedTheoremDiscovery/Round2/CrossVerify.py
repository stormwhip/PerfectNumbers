"""Exact disjoint cyclotomic-layer output cut on fixed Euler B/47."""
import json
import sys
from fractions import Fraction
from hashlib import sha256
from math import gcd, isqrt, prod
from pathlib import Path
from time import perf_counter, process_time

P, Q, E = 398581, 47, 797161
B = 10**2400
BASE = {3:12, P:108, E:1}
BANS = {5,7,11,13,17,19,23,29,31,37,41,43}
HEIGHTS = (18,30,42)
MIN_BASE = 53
GEN = {P:2,Q:5}

def sigma(r, e):
    return (r**(e+1)-1)//(r-1)

def valuation(n, p):
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k

def divisors(n):
    return [d for d in range(1,n+1) if n % d == 0]

def factor(n):
    return [p for p in divisors(n)[1:] if all(p%i for i in range(2,isqrt(p)+1))]

def phi_degree(d, fs):
    return d*prod(p-1 for p in fs)//prod(fs)

def phi_value(r, d, fs):
    top, bot = 1, 1
    for mask in range(1<<len(fs)):
        k = prod(p for j,p in enumerate(fs) if mask>>j&1)
        v = r**(d//k)-1
        if mask.bit_count()%2:
            bot *= v
        else:
            top *= v
    assert top % bot == 0
    return top//bot

def odd_min(r, m):
    first=r if r%2 else r+m
    return first+2*m*max(0,(MIN_BASE-first+2*m-1)//(2*m))

def roots(p, d, fs):
    if d == p:
        return [1]
    # A certified generator gives the complete subgroup; retain exact order.
    return [pow(GEN[p],(p-1)//d*i,p) for i in range(1,d) if all(i%f for f in fs)]

def introot(n, e):
    if e == 1:
        return n
    if e == 2:
        return isqrt(n)
    if n == 0:
        return 0
    lo, hi = 0, 1<<((n.bit_length()+e-1)//e)
    while hi-lo>1:
        mid=(hi+lo)//2
        if mid**e<=n:
            lo=mid
        else:
            hi=mid
    return lo

def potential(r, d, fs, bound):
    if r in BANS or r in (*BASE,Q) or r**(d-1)>bound:
        return False
    if any(r!=t and r%t==0 for t in range(3,200,2)):
        return False  # excludes only witnessed composites
    if pow(2,r-1,r)!=1:
        return False  # Fermat passes are not certified primes
    return all(phi_value(r,d,fs)%z for z in BANS | {E})

def tariffs(p, cap, debt, weight, orders):
    rebates = {}
    count = 0
    depth = {}
    for d in orders:
        fs = factor(d)
        degree = phi_degree(d,fs)
        rs,m = roots(p,d,fs),p
        assert len(rs) == (degree if d!=p else 1) and len(rs)==len(set(rs))
        hi = introot(cap,d-1)
        depth[d]=0
        for k in range(1, (1 if d==p else debt)+1):
            # Roots project uniquely; later minimum bases can only increase.
            if all(odd_min(r,m)>hi for r in rs):
                break
            depth[d]=k
            target = (p*weight)**k
            cutoff = min(hi, 1+introot(target-1,degree))
            for r in rs:
                for q in range(odd_min(r,m),cutoff+1,2*m):
                    count += 1
                    if count > 100000:
                        raise ValueError('candidate budget exceeded')
                    if not potential(q,d,fs,cap):
                        continue
                    f = phi_value(q,d,fs)
                    # Price using actual positive flow; a shallow congruence is
                    # not an alternative row if the true valuation is higher.
                    if valuation(f,p)==k and f<target:
                        by_k=rebates.setdefault(q,{})
                        by_k[k]=min(by_k.get(k,Fraction(1)),Fraction(f,target))
            if d==p or k==debt:
                break
            m1=m*p
            nxt=[]
            for r in rs:
                a,b=divmod(pow(r,d,m1)-1,m)
                assert b==0
                u=(r-a*pow(d*pow(r,d-1,p),-1,p)*m) % m1
                assert u%m==r and pow(u,d,m1)==1
                nxt.append(u)
            rs,m=nxt,m1
    return rebates, count, depth

def setup():
    if not __debug__:
        raise ValueError('run with assertions enabled')
    assert MIN_BASE == 53 and all(t in BANS or t in (*BASE,Q) for t in range(3,MIN_BASE,2)
                                 if all(t%i for i in range(2,isqrt(t)+1)))
    for p, fs in ((P,(2,3,5,7,13,73)),(Q,(2,23))):
        assert all(p%i for i in range(2,isqrt(p)+1)) and factor(p-1)==list(fs)
        assert all(pow(GEN[p],(p-1)//f,p)!=1 for f in fs)
    assert all(E%i for i in range(2,isqrt(E)+1)) and E%4==1
    assert gcd(P-1, Q*23)==1 and gcd(Q-1,P)==1
    assert all(a%2==0 and a>=2 for a in HEIGHTS)
    data={}
    for a in HEIGHTS:
        rows={**BASE,Q:a}
        X=prod(q**e for q,e in rows.items())
        S=prod(sigma(q,e) for q,e in rows.items())
        assert S%4==2 and all(S%q for q in BANS)
        O=S//2
        assert [e-valuation(O,q) for q,e in rows.items()]==[12,107,0,a]
        D=O//gcd(X,O)
        assert gcd(D,prod(rows))==1
        data[a]=(X,D)
    return data

def envelope(rebates, debt):
    # Min-product knapsack: each real base can claim at most one refund;
    # all anonymous undiscounted flow uses unit multiplier 1.
    best=[Fraction(1)]*(debt+1)
    for choices in rebates.values():
        old=best[:]
        for k,r in choices.items():
            for j in range(k,debt+1):
                best[j]=min(best[j],old[j-k]*r)
    return best

def witness_data(rebates, probes, depth):
    bank=[(q,k,f.numerator,f.denominator) for q, choices in sorted(rebates.items())
          for k,f in sorted(choices.items())]
    return {'probes':probes, 'depth':depth, 'rebate_bases':len(rebates), 'rebates':len(bank),
            'bank_sha256':sha256(json.dumps(bank,separators=(',',':')).encode()).hexdigest()}


def run():
    data=setup()
    cap=B//min(X for X,D in data.values())
    assert MIN_BASE**(P-1)>cap and MIN_BASE**(Q*23-1)>cap and MIN_BASE**(Q**2-1)>cap
    po=[d for d in divisors(P-1) if d>1 and d%2 and MIN_BASE**(d-1)<=cap]
    wp,wq=2**18,2**120
    rp, np, dp = tariffs(P,cap,107,wp,po)
    rq, nq, dq = tariffs(Q,cap,max(HEIGHTS),wq,[23,Q])
    pr, qr=envelope(rp,107),envelope(rq,max(HEIGHTS))
    named=(53,71,83209719751)
    assert [set(rq[x]) for x in named]==[{2},{2},{8}]
    q_cond=envelope({q: rows for q,rows in rq.items() if q not in named},18)[18]
    result={}
    for a,(X,D) in data.items():
        f=Fraction(X*D*wp**107*wq**a,3**12)*pr[107]
        trials={ 'unconditional':f*qr[a], 'P_only':Fraction(X*D*wp**107,3**12)*pr[107] }
        if a==18:
            trials['conditional']=f*q_cond
        result[a]={k:{'floor_bits':(v.numerator//v.denominator).bit_length(),'strict_cut':v>B}
                   for k,v in trials.items()}
    assert [a for a,m in result.items() if m['unconditional']['strict_cut']]==[30,42]
    assert result[18]['conditional']['strict_cut']
    assert not any(m['P_only']['strict_cut'] for m in result.values())
    return {'scope':{'bound_power':2400,'base':list(BASE.items()),'ban':sorted(BANS),
                     'euler':E,'mandatory':Q,'heights':HEIGHTS},
            'weight_exponents':{P:18,Q:120},'P_bank':witness_data(rp,np,dp),
            'Q_bank':witness_data(rq,nq,dq),'budget_bits':B.bit_length(),
            'conditional_no_rebate_pairs':[(q,k) for q in named for k in rq[q]],'result':result}


def verify_parent_scope():
    v22=Path(__file__).resolve().parents[2]/'ProofTreeV22'
    sys.path.insert(0,str(v22))
    from RoadB import verify_partition
    bound,children,candidates,_=verify_partition()
    child=children[candidates.index(Q)]
    assert bound==B and dict(child.exact)==BASE and child.euler
    assert child.ban==BANS and child.present=={Q}


def main():
    if sys.argv[1:] not in ([],['--with-baseline'],['--draft-report']):
        raise SystemExit('usage: CrossVerify.py [--with-baseline | --draft-report]')
    w,c=perf_counter(),process_time()
    result=json.loads(json.dumps(run()))
    if sys.argv[1:]!=['--draft-report']:
        assert result==json.loads(Path(__file__).with_name('CrossCertificate.json').read_bytes())
    if sys.argv[1:]==['--with-baseline']:
        verify_parent_scope()
        import importlib.util
        root=Path(__file__).resolve().parents[2]/'OpenSourceSolverResearch/CrossKeyAOE/Edge47'
        spec=importlib.util.spec_from_file_location('edge47_baseline',root/'Replay.py')
        baseline=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(baseline)
        proof=json.loads((root/'Certificate.json').read_bytes())
        old=json.loads(json.dumps(baseline.replay(proof=proof)))
        assert old==proof and tuple(old['hop']['2']['unresolved'])==HEIGHTS
        assert old['even']==old['zero_or_overflow_rejects']+old['hop']['2']['closed']+len(HEIGHTS)
    print(json.dumps(result,indent=2))
    print(f'{process_time()-c:.3f} s CPU, {perf_counter()-w:.3f} s wall',file=sys.stderr)


if __name__=='__main__':
    main()
