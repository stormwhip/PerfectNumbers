"""Square-emitter resultant. Works at either multiplicity c=1,2, even if c is not exact.
Use signed coefficient cancellation to approximate 7^(907-s)/(2m), not a float.
"""
from math import gcd,isqrt
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Color import loss,positive_loss,B
X=7**906;W=7*X;A=(W-1)//6

def square(s,j,c,lo,hi,mlo=1):
    """Evaluate rigorous size tests for a band of r, unknown m>=mlo. True means excluded."""
    Y=7**s;Z=7**(s+j);Q=2*mlo*Y-1
    # D=(W-1)/r^c; t=(r²+r+1)/q. Polynomial resultant eliminating r:
    # c=1: D²(t+1)-D+1 ≡0 mod Z; c=2: (D(t+1)-1)²+D ≡0 mod Z.
    # t includes exactly j sevens, hence q t ≡ -t mod Z. No r in denominators at 7.
    if c==1:
        # D²t <=(W-1)^2*(1+1/r+1/r²)/Q,
        # D² may dominate only when near small r; keep correlated D²<=D²t/7^j.
        K=F((W-1)**2*(lo*lo+lo+1),lo*lo*Q)
        return K*(1+F(1,7**j))<Z # -D+1<=0
    if c==2:
        K=F((W-1)*(lo*lo+lo+1),lo*lo*Q)
        Dmax=min((W-1)//lo**2,K//(7**j));ht=K+Dmax-1
        return ht**2+Dmax<Z
    raise ValueError('need c=1,2')

if __name__=='__main__':
  for c in [1,2]:
    print(c,[(j,next((s for s in range(241,680) if s+j<=906 and square(s,j,c,10**7*7**j,10**400)),None)) for j in [59,90,120,139,200,254]])
