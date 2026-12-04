"""Optimize the fractional rough-carrier charge in positive v3 return pricing."""
from fractions import Fraction
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1ReturnCarrier import CAP,F,S,R,state,load,discount,prepaid_ratio
from H1CycloRough import tree,divisors,sieve,strip,components,cyclo


def run():
    assert __debug__
    prev=load('H1ReturnCarrierReceipt.json'); prior=load('H1Positive3ReturnsReceipt.json'); orig=load('H1F18Receipt.json')
    heights=prev['survivors']; assert len(heights)==len(set(heights))==prev['remaining']
    assert sorted(heights+[e for e,*_ in prev['excluded']])==prior['survivors']
    assert prev['scope']==prior['scope']==orig['scope']==[18,1] and S%4==1 and F[S]==1
    assert all(e%2==0 and e>=6 and e in orig['v3_open'] for e in heights)
    bans=set(orig['conditional_bans']); ps=sieve(CAP); root=tree(ps)
    plan=[]
    for L in (11,17,23,31,43,61,83,109,131,163,199,251,317,397,503,631,797,1009,1259,1601,1999,2521,3169,4001):
        den=24; num=max(t for t in range(den) if CAP**(den-t)>=L**den)
        w=Fraction(num,den)
        assert 0<L<CAP and CAP**(w.denominator-w.numerator)>=L**w.denominator
        ds={p:discount(p,L) for p in ps if p<L and p%3==1 and p not in set(F)|bans}
        plan.append((L,w.numerator,w.denominator,ds))
    gone=[]; live=[]
    for e in heights:
        fixed={**F,3:e}; X,out,D=state(fixed)
        support=tuple(divisors(D,root)); vals={p:R.C.valuation(D,p) for p in support}
        assert len(vals)==len(support) and set(vals).isdisjoint({*fixed,*bans,2})
        rough=strip(D,support); assert gcd(rough,root[0])==1 and rough*prod(p**c for p,c in vals.items())==D
        blocks=components([strip(a,(*fixed,2,*support)) for p,h in fixed.items() for a in cyclo(p,h+1)])
        assert prod(blocks)==rough
        rough*= (CAP+1)**sum(isqrt(a)**2!=a for a in blocks)
        known=prod(p**(c+c%2) for p,c in vals.items())
        gap=e-R.C.valuation(out,3); assert gap>=0
        for L,b,k,ds in plan:
            d=prod((v for p,v in ds.items() if p not in vals),start=Fraction(1))
            d*=prod(prepaid_ratio(p,L,c) for p,c in vals.items() if p%3==1)
            a=X*known*d.numerator*L**(2*gap)
            if a**k*rough**b>(R.B*d.denominator)**k:gone.append([e,L,b,k]);break
        else:live.append(e)
    assert sorted(live+[e for e,*_ in gone])==heights
    return dict(scope=[18,1],prior=len(heights),positive_only=True,excluded=gone,survivors=live,remaining=len(live))


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1FractionalCarrierReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
