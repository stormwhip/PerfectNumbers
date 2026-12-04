"""Global 3-adic return budget with distinct small ordinary emitters."""
from fractions import Fraction
from math import prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1F18 import F,S,R,state
from H1CycloRough import load,sieve


def discount(p,L):
    # Return a requires input exponent >= 3**a-1. Successive ratios
    # p**(2*3**a)/L**2 increase strictly, so the global minimum is finite.
    a=0
    while p**(2*3**a)<L*L:a+=1
    return Fraction(p**(3**a-1),L**(2*a))


def run():
    assert __debug__
    prev=load('H1Positive3Receipt.json'); orig=load('H1F18Receipt.json')
    assert prev['scope']==orig['scope']==[18,1] and prev['v3_positive_only']
    heights=[e for e,*_ in prev['survivors']]
    assert sorted(heights+[e for e,*_ in prev['excluded']])==orig['v3_open'][1:]
    assert heights==sorted(set(heights)) and prev['remaining']==len(heights)
    assert S%4==1 and F[S]==1 and all(h%2==0 for p,h in F.items() if p!=S)
    fixed={*F,3}; bans=set(orig['conditional_bans']); cuts=[]; live=[]
    table={}
    for L in (200,400,600,800,1000,1400,2000):
        eligible=[p for p in sieve(L) if p<L and p%3==1 and p not in fixed|bans]
        table[L]={p:discount(p,L) for p in eligible}
    for e in heights:
        rows={**F,3:e}; X,out,D=state(rows)
        debt=e-R.C.valuation(out,3); assert debt>=0
        for L,ds in table.items():
            d=prod(ds.values(),start=Fraction(1))
            if X*d.numerator*L**(2*debt)>R.B*d.denominator:
                cuts.append([e,L]);break
        else:live.append(e)
    assert sorted(live+[e for e,L in cuts])==heights
    return dict(scope=[18,1],positive_only=True,prior=len(heights),excluded=cuts,survivors=live,remaining=len(live))


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1Positive3ReturnsReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
