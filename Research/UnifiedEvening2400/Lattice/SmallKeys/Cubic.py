"""Charge actual non-square ordinary rows at weight four; square rows at weight two."""
import sys
from pathlib import Path
from math import gcd,prod,isqrt
from fractions import Fraction
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Internal import get,B
sys.path.insert(0,str(HERE.parents[2]/'AstraFinalAfternoon2400'/'Three'))
from Prices import root_levels,divisors,exact_supply
BAN=(7,11,13,19,31)
@cache
def calc(h):
    p,X,D=get(h);cap=h-1;U={}; V={};seen=set()
    for o in divisors(p-1):
        if o<3 or o%2==0 or o>=5100:continue
        # h_even>=4 minimum compatible; if o=3 it is 8, not 4.
        f=8 if o==3 else o-1
        if 5**f>=p**(4*cap):continue
        for j,m,roots in root_levels(p,o,cap):
            goal=m**4
            for r in roots:
                if r in (3,797161,p,*BAN) or r<5 or not r%2:continue
                if (r.bit_length()-1)*f>=goal.bit_length() or r**f>=goal:continue
                if any(r!=v and r%v==0 for v in (3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)):continue
                if X*(D//gcd(D,r**f))*r**f>B or any(pow(r,o,v)==1 and (r%v!=1 or o%v==0) for v in (*BAN,797161)):continue
                if pow(2,r-1,r)!=1:continue
                if j>=1:U[r]=max(U.get(r,1),Fraction(goal,r**f));seen.add((r,o,j))
    assert all(type(x) in (Fraction,int) for x in U.values());return U,seen

def run(h):
    p,X,D=get(h); U,rows=calc(h)
    # A square target supplier has order 3 only and may have weight-2 deficits;
    # reuse frozen price in a separate, disjoint square/non-square split.
    from CleanPrice import price2
    from Explore import CASES
    V,E=price2(CASES[f'12-1-{h}'],p);assert set(E)=={1093}
    # b is total p-supply from square rows, all others have weight-4 minus U.
    C=prod(U.values(),start=Fraction(1))*prod(E.values(),start=Fraction(1));
    b=next(j for j in range(h) if X*p**(4*(h-1)-2*j)<=B*C)
    print('h',h,'ordinary weight4 losses',len(U),'loss_dig',len(str(int(prod(U.values(),start=Fraction(1)))))-1,'square supply >=',b,'witnesses',[(r,o,j) for r,o,j in sorted(rows)][:30],flush=True)
    return b,C
if __name__=='__main__':
    for h in (102,108):run(h)
