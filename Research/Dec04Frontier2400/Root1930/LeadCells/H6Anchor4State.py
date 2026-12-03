"""Sharp substate for the as-yet-open h6/anchor22/pivot47^4: do not mark it closed."""
import sys
from pathlib import Path
from fractions import Fraction as F
from math import prod
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ManyH6 import R,ANCHOR

def run():
    row={19:30,R.T:2,R.SECOND[2]:6,ANCHOR:22,47:4};out=prod(R.C.sigma(p,e) for p,e in row.items());vs=(3,11,13,31,43);assert all(out%p==0 for p in vs);assert out%5 and out%7
    def envelope(over):
        # All except 13 among these non-fixed mandatory odd primes are 3 mod 4, hence ordinary; grant 13 the Euler exponent 1 even if Euler is elsewhere.
        d={**row,**{p:(1 if p==13 else 2) for p in vs},**over};return prod(F(R.C.sigma(p,e),p**e) for p,e in d.items())
    assert envelope({3:4})>2 and envelope({7:2})>2
    assert (3**3-1)//2==13 and R.C.sigma(11,2)%7==0 and R.C.sigma(11,4)%5==0
    # 13 could be Euler or ordinary. A fixed 3^2 produces one additional copy of 13.
    assert R.C.valuation(out*13,13)>=2
    return {'cell':[22,47,4],'forced_exact_3':2,'forbidden':[5,7],'height_11_minimum':6,'incoming_13_at_least':2,'closed':False}
if __name__=='__main__':
    from H6LocalBans import run as full
    assert full()['whole_h6_forbids']==5;print(run())
