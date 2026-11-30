"""No high Euler at (3^6,1093^156,2035349^46): isolate the Euler row; cap a third power of its large-target flow."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Joint156 import *

def K(target,cap):
    # v_p(alpha+1)<=1 at small target and zero at large target; an odd prime order dividing alpha+1 may be even (2 mod4).
    hmax=(B//X).bit_length();ell=1
    while ell*target<=hmax+1:ell*=target
    C=1;arg=None
    for o in divisors(target-1):
        if o<2 or o%4==0 or o>hmax+1:continue
        e=max(5,o-1)
        for j,m,rs in root_levels(target,o,cap):
            # first representative sufficient for lower bound, not even required prime.
            z=min(rs)
            if (z.bit_length()-1)*e>=(B//X).bit_length() or z**e>B//X:break
            factor=(m+z-1)//z
            if factor>C:C=factor;arg=(o,j)
    return C*ell,arg

def run():
    cp,ct=155,45;kp,x=K(p,cp);kt,y=K(t,ct);Vloss={}
    for z,k,u,v in A.enum(p,t,155,45,2,6):
        if z in fix or u>cp or v>ct or isqrt(z)**2==z:continue # ordinary only; genuine primes cannot be squares
        mass=z**k
        if X*D*(mass//gcd(D,mass))>B:continue
        Vloss[z]=max(Vloss.get(z,F(1)),F(p**(2*u)*t**(6*v),mass))
    V=X*p**(2*cp)*t**(6*ct)/prod(Vloss.values(),start=F(1));lower=V/(kp**2*kt**3*t**(3*ct));print('Kp,Kt',kp,kt,x,y,'V',floor10(V),'global high floor',floor10(lower),'exceeds?',lower>B,flush=True);assert lower>B
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);run()
