"""Combine exact 3-adic return cost with compulsory carrier mass."""
from fractions import Fraction
from math import gcd,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1Positive3Returns import F,S,R,state,load,discount
from H1CycloRough import tree,divisors,sieve,strip

CAP=4000000


def prepaid_ratio(p,L,c):
    # Pay the ordinary ceiling and the minimum output exponent jointly.
    h=c+c%2
    lo=0
    while p**(2*3**lo)<L*L:lo+=1
    edge=0
    while 3**(edge+1)-1<=h:edge+=1
    return min(Fraction(p**(max(h,3**a-1)-h),L**(2*a)) for a in {lo,edge,edge+1})


def run():
    assert __debug__
    prev=load('H1Positive3ReturnsReceipt.json'); parent=load('H1Positive3Receipt.json')
    heights=prev['survivors']; assert sorted(heights+[e for e,L in prev['excluded']])==[e for e,*_ in parent['survivors']]
    assert prev['scope']==parent['scope']==[18,1] and S%4==1 and F[S]==1
    orig=load('H1F18Receipt.json'); assert orig['scope']==[18,1]
    assert heights==sorted(set(heights)) and len(heights)==prev['remaining']
    assert all(e>=6 and e%2==0 and e in orig['v3_open'] for e in heights)
    bans=set(orig['conditional_bans']); ps=sieve(CAP); root=tree(ps)
    thresholds=(200,400,600,800,1000,1300,1600,2000)
    disc={L:{p:discount(p,L) for p in ps if p<L and p%3==1 and p not in set(F)|bans} for L in thresholds}
    cuts=[]; live=[]
    for e in heights:
        X,out,D=state({**F,3:e}); assert gcd(D,prod(bans))==1
        support=tuple(divisors(D,root)); vals={p:R.C.valuation(D,p) for p in support}
        assert len(vals)==len(support)
        assert set(vals).isdisjoint({*F,2,3})
        rough=strip(D,support); assert gcd(rough,root[0])==1 and rough*prod(p**c for p,c in vals.items())==D
        known=prod(p**(c+c%2) for p,c in vals.items())
        gap=e-R.C.valuation(out,3); assert gap>=0
        for L,ds in disc.items():
            assert L*L<=CAP
            d=prod((v for p,v in ds.items() if p not in vals),start=Fraction(1))
            d*=prod(prepaid_ratio(p,L,c) for p,c in vals.items() if p%3==1)
            a=X*known*d.numerator*L**(2*gap)
            if a*a*rough>(R.B*d.denominator)**2:
                cuts.append([e,L]);break
        else:
            # Independent cheaper full-input test, for thresholds beyond sqrt(CAP).
            L=2700; d=prod(discount(p,L) for p in ps if p<L and p%3==1 and p not in set(F)|bans)
            if X*d.numerator*L**(2*gap)>R.B*d.denominator:cuts.append([e,L])
            else:live.append(e)
    assert sorted(live+[e for e,L in cuts])==heights
    return dict(scope=[18,1],positive_only=True,prior=len(heights),excluded=cuts,survivors=live,remaining=len(live))


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1ReturnCarrierReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
