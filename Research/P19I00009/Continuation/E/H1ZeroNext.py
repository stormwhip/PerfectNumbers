"""Continue the zero-three v5 market without replaying the archived mask."""
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroMarket import P, T, Q, B, sig_mod, small_data, exceptions
from H1ZeroBudgetManifest import manifest, Z

EXPECTED=((476,2464),(480,2456),(488,2463),(524,2743),(576,2534),(554,2618),(570,2519),(568,2525),
          (564,2571),(558,2539),(562,2551),(548,2591),(550,2562),(556,2504),(552,2519),(544,2576),
          (542,2519),(538,2528),(546,2515),(536,2560))


def price(es):
    assert __debug__
    M=manifest()
    assert es and len(es)<=20 and len(es)==len(set(es)) and set(es)<=set(M['remaining'])
    ps,rt=small_data()
    pool,steps=exceptions(P.outer_capacity(),P.D0,29)
    assert pool is not None
    cert=P.O.owner_registry()
    out=[]
    for e in es:
        fixed={**P.F,5:e}
        X,Y,D=P.state(fixed)
        assert D%3 and Y%3
        gaps={p:h-P.val(Y,p) for p,h in fixed.items()}
        J,H=gaps[T],gaps[Q]
        assert 0<=J<=P.D0 and 0<=H<=29 and min(gaps.values())>=0
        known=tuple(P.divisors(D,rt))+{10:(12207031,),12:(305175781,)}.get(e,())
        assert len(known)==len(set(known)) and all(cert(p) and p not in fixed and D%p==0 for p in known)
        parity={p:(lambda a:a+a%2)(P.val(D,p)) for p in known}
        ar={**fixed,**parity}
        x=prod(p**h for p,h in ar.items()); s=prod(P.R.C.sigma(p,h) for p,h in ar.items())
        rough=P.strip(D,known)
        blocks=P.components([P.strip(b,(2,*fixed,*known)) for p,h in fixed.items() for b in P.cyclo(p,h+1)])
        assert gcd(rough,rt[0])==1 and prod(blocks)==rough
        U=B//(x*rough*(P.CAP+1)**sum(isqrt(b)**2!=b for b in blocks))
        if s>2*x or not U:
            out.append(dict(v5=e,closed=True,reason='mandatory_abundance' if s>2*x else 'mandatory_size'))
            continue
        caps=tuple(gaps.values())
        coords=tuple(gaps)
        modules=tuple(p**(a+1) for p,a in gaps.items())
        ti=coords.index(T);qi=coords.index(Q)
        tp=[T**(4*j) for j in range(J+1)]; qp=[Q**(4*b) for b in range(H+1)]
        norm=lambda v,w:Fraction(w*w,tp[v[ti]]*qp[v[qi]])
        # Keep the other fixed receiver capacities jointly too. This cannot
        # credit omitted non-discounted anonymous rows toward those returns.
        zero=(0,)*len(caps)
        dp={zero:1}
        for p in sorted(set(known)|(pool-fixed.keys()-{3})):
            h=parity.get(p,2); w=p**h
            cap=U*w if p in parity else (U if D%p else B//X)
            col={}
            while w<=cap:
                if sig_mod(p,h,3):
                    z=tuple(sig_mod(p,h,n) for n in modules)
                    if all(z):
                        v=tuple(P.val(z0,q) for z0,q in zip(z,coords))
                        if p in parity or (norm(v,w)<1 and s*P.R.C.sigma(p,h)<=2*x*w):
                            col.setdefault(v,w)
                w*=p*p; h+=2
            nxt={} if p in parity else dp.copy()
            for v,a in dp.items():
                for w,b in col.items():
                    u=tuple(j+k for j,k in zip(v,w))
                    if all(a0<=b0 for a0,b0 in zip(u,caps)):
                        val=a*b
                        if u not in nxt or val<nxt[u]:nxt[u]=val
            dp=nxt
        if not dp:
            out.append(dict(v5=e,closed=True,reason='empty_market'))
            continue
        lb=X*X*tp[J]*qp[H]*min(norm(v,w) for v,w in dp.items())
        out.append(dict(v5=e,closed=lb>B*B,floor=(len(str(lb.numerator//lb.denominator))-1)//2,
                        named=len(parity),dp=len(dp)))
    return dict(scope=[18,1,0],prior=len(M['remaining']),census=steps,rows=out)


def cover():
    """Exact inherited set difference; price certificates are checked by --check."""
    old=manifest()['remaining']; cut=sorted(e for e,_ in EXPECTED)
    assert len(cut)==len(set(cut))==20 and set(cut)<=set(old)
    remaining=sorted(set(old)-set(cut))
    assert len(remaining)==252
    return dict(scope=[18,1,0],axis='v5',parent=old,closed=cut,remaining=remaining)


def high(offset,count):
    assert 0<=offset and 1<=count<=20
    M=manifest(); floors=Z.live_scope()
    q=sorted(M['not_tested'],key=lambda p:(floors[p],p),reverse=True)
    return tuple(q[offset:offset+count])


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('e',nargs='*',type=int)
    a.add_argument('--high',nargs=2,type=int,metavar=('OFFSET','COUNT'))
    a.add_argument('--first',action='store_true',help='price the three prior marginal leaves plus the 17 highest untouched')
    a.add_argument('--check',action='store_true',help='recompute all 20 frozen leaf inequalities')
    a.add_argument('--manifest',action='store_true',help='list exact v5 parent, cut and complement without recomputing price')
    arg=a.parse_args(); assert sum(map(bool,(arg.e,arg.high,arg.first,arg.check,arg.manifest)))<=1
    es=((476,480,488)+high(0,17) if arg.first or arg.check else high(*arg.high) if arg.high else tuple(arg.e) if arg.e else (476,480,488))
    if arg.manifest:
        z=cover()
    else:
        z=price(es)
        if arg.check:
            assert z['scope']==[18,1,0] and z['prior']==272 and z['census']==2714
            assert tuple((r['v5'],r['floor']) for r in z['rows'])==EXPECTED and all(r['closed'] for r in z['rows'])
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
