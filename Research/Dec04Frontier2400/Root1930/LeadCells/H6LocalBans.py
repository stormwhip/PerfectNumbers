"""Derive local restrictions from the h6 fiber itself. No blanket ban on 5 or 7 in key (19,30)."""
from pathlib import Path
from fractions import Fraction as F
from math import prod
import sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ManyH6 import R,ANCHOR

def run():
    row={19:30,R.T:2,R.SECOND[2]:6};out=prod(R.C.sigma(p,e) for p,e in row.items());assert all(out%p==0 for p in (3,13,43,ANCHOR));assert R.C.valuation(out,3)==1
    def lower(t,three):
        # Grant exponent 1 to each possible Euler base in turn, or none in this subset.
        return min(prod(F(R.C.sigma(p,e),p**e) for p,e in ((s,30 if s==19 else three if s==3 else 1 if s==eu else 2) for s in (3,13,19,43,t))) for eu in [None,*[s for s in (3,13,19,43,t) if s%4==1]])
    assert lower(5,2)>2 and lower(7,4)>2 and lower(7,2)<2
    assert R.C.valuation(out*R.C.sigma(ANCHOR,2)*R.C.sigma(719850697,2),3)>=3
    return {'whole_h6_forbids':5,'conditional':'7 excluded when 3^4 | N; if 7 | N then 3^2 || N','five_floor':str(lower(5,2)),'seven_floor':str(lower(7,4))}
if __name__=='__main__':print(run())
