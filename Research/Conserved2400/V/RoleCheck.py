"""Check union of possible emitter roles and high exponent terminal comparisons.
Only the cubic source with q|Phi3 can escape the no-three Theta families; no j=0/1-subcase survives j>=59.
"""
from ColorCheck import losses,ordone
from math import gcd
B=10**2400;X=7**906;E=906

def main():
    D=ordone(8,7)*losses([E])[E]**30;assert 3**5101>B and 7**5>5101
    for s in range(241,680):
        q=2*7**s-1;G=7**(8*E+23*(E-s));J=4
        # Cubic, q in Phi3, h>=8: retained r^8(h-2) >= r^48 > (2q/3)^24.
        assert G*q*(2*q)**24*D.denominator>3**24*B**8*D.numerator*7**(23*J)
        # q not in Phi3: if ord7(r)=3, residual quotient divisible by q*7^d, d<=4.
        assert G*q**8*(124*q)**8*D.denominator>125**8*B**8*D.numerator*7**(4*15)
    # 3-present: j>=130 => order3 and h=2 or >=8. Discount U is retained only once across rows.
    assert 10**220 * 7**(6*130-32) > 10**111 * 7**679 * 579125**4
    assert (2*7**116-1)**2*2>3*49**116 and 2*10**220>10**111*7**129
    print('PASS all nonquadratic cases, via known j>=59/130 and distinct source accounting')
if __name__=='__main__':
    assert __debug__;main()
