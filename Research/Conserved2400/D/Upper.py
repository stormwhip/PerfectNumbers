"""External one-time Euler q repaid from a single row, including overlaps with two target columns."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Transfer import *
# B/(X D R K) and Z/R bound the emitter input and available prepayment.
# For internal r and target charge g, r^h >= (2/3) q*g (q emitted on top of both fixed targets).
# (a) g could be 1, so a new lower bound is needed from the actual output after removing target support.
# Let G=sigma(r^h)/g; fixed rows imply D*G | N, G coprime to r,X. Thus L*r^(h-c)*G | N.
# G>=q, but if h is much larger than log(q)/log(r), G>=r^h / remaining target budget.
# Combining with supplied mass by residual subgroup leads to only fractional gains vs L R K q^2.
# Stronger: q prime > both blocks, r in Z, q | Phi_o(r), r is a quadratic residue mod q.
# q<r^d(10001/10000); as r^c large, Z/r^c is a small cofactor with constrained primitive progression.
# Use modular perfect power sieve on k=Z/r^c directly: k>=U for c large, not just k>=1e8.
from math import gcd
from functools import cache
@cache
def prime(z):return z>=2 and all(z%k for k in range(2,isqrt(z)+1))
@cache
def sieve_power(Z,c,ell,period):
    # Every prime factor of Z is 1 mod 2ell, hence k=1 mod 2ell.
    # Non-units omitted modulo auxiliary primes, after Z%a checked.
    mod=2*ell;rs=[1]
    for a in range(3,3000):
        if not prime(a) or mod%a==0 or Z%a==0 or gcd(c,a-1)==1:continue
        ok={Z*pow(pow(t,c,a),-1,a)%a for t in range(1,a)}
        if len(rs)*len(ok)>50000:continue
        inv=pow(mod,-1,a);rs=[r+mod*((u-r)*inv%a) for r in rs for u in ok];mod*=a
        if mod>=period:break
    res=min(r+mod*max(0,(R-r+mod-1)//mod) for r in rs)
    return max(R,res)
# Faster, stronger: use the mother form Z = r^c k with c large. For k below range,
# via splitting c, resonances yield sieve residue classes, then efficiently discard remaining k by another power-residue modulus.
if __name__=='__main__':
 for c in [23,46,42,37,14,44,28,22,11]: print(c,sieve_power(A,c,269,10**50),flush=True)
