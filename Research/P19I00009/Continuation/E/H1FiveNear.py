"""Joint support, parity, and upper abundancy on the high floor v5 coordinates."""
from collections import Counter
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H1Five import B, F, O, R, S, HERE, components, cyclo, divisors, sig_mod, sieve, state, strip, tree, val

CAP=10**6


def named_dp(fixed, known, lo, booked):
    """Compatible named returns into all exact fixed rows, at cheapest cost."""
    y=prod(R.C.sigma(q,f) for q,f in fixed.items())
    ps=tuple(fixed)
    gap=tuple(fixed[q]-val(y,q) for q in ps)
    powers=[tuple(q**j for j in range(a+2)) for q,a in zip(ps,gap)]
    budget=B//booked
    dp={(0,)*len(ps):1}
    for p in known:
        col={}
        u=1
        e=lo[p]
        while u<=budget:
            if sig_mod(p,e,3):
                z=tuple(sig_mod(p,e,a[-1]) for a in powers)
                if all(z):
                    v=tuple(val(m,q) for m,q in zip(z,ps))
                    col.setdefault(v,u)
            u*=p*p
            e+=2
        out={}
        for a,x in dp.items():
            for b,y in col.items():
                w=x*y
                s=tuple(i+j for i,j in zip(a,b))
                if w<=budget and all(i<=j for i,j in zip(s,gap)):
                    if s not in out or w<out[s]:out[s]=w
        if not out:return None
        dp=out
    return min(dp.values())


def abundance_impossible(fixed, known, booked, primes):
    """Reserve every compulsory power; optimize extra small-base abundancy."""
    assert booked<=B
    # If distinct extras <= CAP are sorted, their ith base is at least
    # the ith unused prime. The same greedy prefix minimizes the square
    # input cost and simultaneously maximizes upper abundancy.
    num=prod(R.C.sigma(p,e) for p,e in fixed.items())*prod(known)
    den=prod(p**e for p,e in fixed.items())*prod(p-1 for p in known)
    pay=booked
    first_unused=None
    for p in primes:
        if p in known or p in fixed or p<=3:continue
        if pay*p*p>B:
            first_unused=p
            break
        pay*=p*p;num*=p;den*=p-1
    assert first_unused is not None
    # Bound all bases above CAP from the whole budget, even though much
    # of it is already paid. Compute the exact cap without logarithms.
    k=0; u=1
    while u*(CAP+1)**2<=B:
        k+=1;u*=(CAP+1)**2
    return num*(CAP+1)**k < 2*den*CAP**k, first_unused


def run():
    assert __debug__
    parent=json.loads((HERE/'H1FiveReceipt.json').read_bytes())
    assert parent['scope']==[18,1,0] and parent['target']==5
    selected=[e for e,f in parent['open'] if f>=2350]
    assert len(selected)==len(set(selected))==18
    reg=O.owner_registry(); primes=sieve(CAP); rt=tree(primes)
    results={}
    for e in selected:
        fixed={**F,5:e}
        X,Y,D=state(fixed)
        assert D%3 and F[S]==1
        known=tuple(sorted({4241,*divisors(D,rt)}))
        assert all(D%p==0 and p not in fixed and reg(p) for p in known)
        rough=strip(D,known)
        assert gcd(rough,rt[0])==1
        blocks=components([strip(z,tuple(fixed)+known+(2,)) for p,h in fixed.items() for z in cyclo(p,h+1)])
        assert prod(blocks)==rough
        lo={p:(lambda v:v+v%2)(val(D,p)) for p in known}
        debt=sum(isqrt(b)**2!=b for b in blocks)
        booked=X*rough*(CAP+1)**debt*prod(p**lo[p] for p in known)
        if booked>B:
            results[str(e)]=['parity',len(str(booked))-1,debt]
            continue
        joint=named_dp(fixed,known,lo,booked)
        if joint is None:
            results[str(e)]=['joint',len(str(booked))-1,debt]
            continue
        booked*=joint
        too_little,nextp=abundance_impossible(fixed,known,booked,primes)
        results[str(e)]=['abundance' if too_little else 'open',len(str(booked))-1,debt,nextp]
    counts=Counter(row[0] for row in results.values())
    return dict(scope=[18,1,0],target=5,selected_floor=2350,prior=len(parent['open']),
                remaining=len(parent['open'])-len(results)+counts['open'],counts=dict(counts),results=results)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:
        assert z==json.loads((HERE/'H1FiveNearReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
