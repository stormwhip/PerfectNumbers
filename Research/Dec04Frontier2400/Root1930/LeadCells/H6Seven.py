"""Whole original h6 anchor 2, pivot 719850697 to the first. No factor-search input."""
from pathlib import Path
from fractions import Fraction as F
from math import prod
import sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ManyH6 import R,ANCHOR;from BigPrime import prime64

def run():
    assert __debug__;p=719850697;row={19:30,R.T:2,R.SECOND[2]:6,ANCHOR:2,p:1};assert prime64(p) and p%4==1;out=prod(R.C.sigma(t,e) for t,e in row.items());assert R.C.valuation(out,3)==2
    # All remaining owners are ordinary since p is Euler. They must have even exponent.
    ss=(3,7,13,43,139,369913,181,499,15901,38167,38239,418699);assert all(t not in row and prime64(t) and out%t==0 for t in ss);assert len(set(ss))==len(ss)
    I=lambda d:prod(F(R.C.sigma(t,e),t**e) for t,e in d.items())
    d={**row,**{t:2 for t in ss}};v=I({**d,7:4});assert v>2;assert I({**d,3:4})>2
    # Thus v_7(N)=v_3(N)=2. But the 7^2 row contributes another 3 beyond the fixed two.
    assert R.C.valuation(R.C.sigma(7,2)*out,3)==3;return {'anchor':2,'pivot':p,'height':1,'required':{'3':2,'7':2},'incoming_3':3}
if __name__=='__main__':print(run())
