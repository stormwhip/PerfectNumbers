"""No-three coloured budget: residue tax of each INTERNAL ordinary factor, including all multiplicities.
A separate optional N^8 certificate; unrelated to a transfer from another key.
"""
from fractions import Fraction as F
from math import gcd
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Color import loss,positive_loss
B=10**2400;X=7**906; A=(7*X-1)//6;C=10**7;k=8;w=7;a=k-w;c=2*k+w

def base(d=1):
    # For an ordinary nonemitter row satisfying claimed inequalities, its cut cost,
    # AFTER its 23x7 valuation fee, covers the a_r-th power to exponent d/10.
    # Pure rational checks; use v_r(A)<=h, not a purported known factorisation.
    # positive colour (k-w)=1: order one requires h>=7^j-1; r>C gives abundant margin.
    assert 10>d and C**(6*(10-d))>=7**(10*c)
    # Negative-colour ordinary with cubic inflow b+j: h>=2+18j.
    # no loss if h>=4 (then h>=8), since internal gain r>C*7^b.
    assert (k*10-d)*8+2*w*10>=30*10
    # j>=1: h>=2+18j; spend 8 powers in this previous test, h-8>=12j.
    assert C**(12*(10*k-d))>=7**(10*c)
    # h=2: c_r<=2. If c_r=2, b<=139; otherwise b<=254.
    for nu,t in [(1,254),(2,139)]:
        # r^(30 - nu*d/10) >= (7^t)^30, from r>C7^t and t bounded.
        assert C**(300-nu*d)>=7**(t*nu*d)
    # any other zero-supply ordinary: c_r<=h and at least one h input retained.
    return True

if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);ds=[d for d in range(1,10) if C**(6*(10-d))>=7**(10*c) and all(C**(300-n*d)>=7**(t*n*d) for n,t in [(1,254),(2,139)])];d=max(ds);assert base(d);print('internal A tax exponent on N^8:',F(d,10));print('extra strict floor on N^8:',(len(str(A**d))-1)//10)
