"""A relaxed small ordinary income test uniform for q>=200197, including interior q<=10^8."""
import sys
from pathlib import Path
old=Path(__file__).resolve().parents[2]/'Conserved2400'/'D';sys.path.insert(0,str(old))
import Premium as P
from fractions import Fraction as F
from functools import cache
Z=P.Z;raw=Z.children;minimum=2*31*3229-1
@cache
def children(r,h):
    out,ab=raw(r,h)
    return {d:k for d,k in out.items() if d<minimum},ab
if __name__=='__main__':
    assert minimum==200197
    # q may be small, but its abundance is assigned the external reserve, not an ordinary bill.
    Z.tail*=F(minimum,minimum-1);Z.children=children
    P.prove(int(sys.argv[1]),P.bank())
