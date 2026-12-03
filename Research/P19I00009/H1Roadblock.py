"""Exact Ochem–Rao abundance-budget roadblock cut at two h1 support states."""
from fractions import Fraction
from math import prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1F18 import F,O,R,state


def run():
    assert __debug__
    sig=R.C.sigma; reg=O.owner_registry()
    assert all(reg(p) for p in (*F,3,5,4241,1093))
    candidates=tuple(O.primes(100000))
    out=[]
    for e in (0,6):
        fixed={**F,**({3:e} if e else {})}
        X,_,D=state(fixed)
        owners=(5,4241,1093) if e else (5,4241)
        assert all(D%p==0 for p in owners)
        lower={p:(lambda c:c+c%2)(R.C.valuation(D,p)) for p in owners}
        paid=X*prod(p**a for p,a in lower.items())
        assert paid<=R.B
        upper=Fraction(prod(sig(p,a) for p,a in fixed.items()),X)*prod(Fraction(p,p-1) for p in owners)
        if upper>=2:
            out.append(dict(height=e,status='no_deficit'));continue
        space=R.B//paid
        def test(L):
            a=L*L; n=0; p=1
            while p<=space//a:p*=a;n+=1
            return upper.numerator*L**n<2*upper.denominator*(L-1)**n,n
        lo=3; hi=4
        while not test(hi)[0]:hi*=2
        while hi-lo>1:
            m=(hi+lo)//2
            if test(m)[0]:hi=m
            else:lo=m
        ok,n=test(hi); assert ok and n>=0
        # Among t distinct allowed primes >=L, their ordered first t
        # simultaneously minimize input size and maximize upper abundancy.
        def distinct(L):
            pnum, pden=upper.numerator,upper.denominator
            used=paid; count=0
            for p in candidates:
                if p<L or p in fixed or p in owners:continue
                if used*p*p>R.B:return pnum<2*pden,count,p
                used*=p*p;pnum*=p;pden*=p-1;count+=1
            raise AssertionError('bounded prime table did not exceed size budget')
        a,b=4,hi
        while b-a>1:
            m=(a+b)//2
            if distinct(m)[0]:b=m
            else:a=m
        strict,k,stop=distinct(b); assert strict
        out.append(dict(height=e,status='forces_additional_prime',strict_prime_bound=hi,
                        distinct_prime_bound=b,maximum_distinct_unknown=k,first_unaffordable_prime=stop,
                        maximum_unknown_count_at_bound=n,fixed=list(fixed),named=list(owners)))
    return dict(scope=[18,1],branches=out)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==json.loads((HERE/'H1RoadblockReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
