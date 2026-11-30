"""Euler primes outside both blocks are bounded: q < 10^602.

Theorem (EMIT-SQUARE).  Let N be odd with sigma(N)=2N and N<=10^2400.  Put
s=3229, X=31^268*s^102, A=Phi_269(31)/s, C=Phi_103(s), D=AC, L=X*D, and let
q^a be the Euler component.  If q>max(A,C) then q<10^602; with the sharper
roughness R=10^10+1 (Theory/Rough.py) the same proof gives q<10^599, and with
R=10^11+1 (Theory/Rough.py) q<10^598.

Frozen hypotheses (repository receipts; H4 and H5 are computed certificates):
  H1  X*D | N, gcd(X,D)=1, X=(31^134*s^51)^2 is a square.
  H2  A,C are coprime composites, neither a square nor a perfect power.
  H3  A and C have no prime factor < R; every prime r|Z, Z in {A,C},
      satisfies r = 1 mod 2*ell with ell = 269 resp. 103.
  H4  small-input tax (Conserved2400/D/Abundance.py 56, 32263 nodes, replayed
      in V): the bare input product prod r^h over ALL ordinary bases r<=10^8
      with r not in {31,3229,q} exceeds 10^56.
  H5  sigma(r^h) <= (3/2) r^h for prime r>=3, and q does not divide sigma(q^a).

Proof.  Let r^h || N emit q, i.e. q | sigma(r^h).  r is neither 31 nor s: those
rows emit only primes dividing A*s resp. C, all <= max(A,C) < q.  Hence r^h is
an ordinary row, so h is even, and q <= sigma(r^h) <= 1.5 r^h by H5.

If r divides neither block, q is an external emitter and r, q are coprime to L,
so L*q*r^h divides N.  Hence N > 2Lq^2/3, and 2Lq^2 > 3B already gives
q < 10^446 (an explicit integer check in sufficient()).  So let Z in {A,C}
contain r, c=v_r(Z)>=1 and k=Z/r^c.

k>1 is R-rough, hence k>=R.  If h=c then r^c = r^h > 2q/3, while
r^c = Z/k <= Z/R < q/R < 2q/3 since q>Z, a contradiction.  So h>c; as h is
even, h>=c+2 for even c and h>=c+1 for odd c.

Since N=q^a*M^2 with gcd(q,M)=1 and X is a square, every p|D, p!=q, has even
v_p(N)>=v_p(D), so an odd v_p(D) forces one further p in N.  Therefore
  N >= X*q*r^(h-c)*D*ker(D),
where ker(.) is the product of primes occurring to an odd power (X already
carries the two fixed rows, so D -- not "the fixed rows" -- is the cofactor).
ker(k) and ker(Z') are both coprime to r, to q, to 31, s and to the tax primes
(which are < R), so nothing is counted twice; H4 gives
  (1)   L*q*10^56*R*layer*r^(h-c) <= N <= B,
with layer = 1 or R according as k is a square or not (ker(k)>=1 resp. >=R).
Z is not a square (H2), so k square with c even is impossible.  Hence
  (2)   r^c <= Z/R  if k is not a square,    r^c <= Z/R^2  if k is a square.

Finally r|Z gives r^h<=Z<=B, and R^1000>B, so h<1000 here; also q>h+1 (q
exceeds 10^446).  Thus ord_q(r) is not 1: if ord_q(r)=1 then q|r-1 and
q|sigma(r^h)=1+r+...+r^h == h+1 (mod q), contradicting q>h+1.  So
d=ord_q(r)>1 divides h+1, sigma(r^h)=prod_{d|h+1,d>1} Phi_d(r), and
q divides Phi_d(r) <= (r+1)^phi(d) <= (r+1)^phi(h+1).  Therefore each admissible
(c,h,square) needs a prime r with
  (3)   R<=r<=hi  and  (r+1)^phi(h+1) >= q,
hi = min( floor(Z/mass)^(1/c), floor(budget)^(1/(h-c)) ), mass=R resp. R^2,
budget = B//(L*10^56*R*layer*q).  The enumeration below covers all c with
R^c<=Z and every even h with R^(h-c)<=budget; it is finite since R>=10^8.
At q=10^602 no branch survives, and the left side of (3) is monotone in q
through hi, so every q>=10^602 is impossible.  With R=10^10+1 the same run
clears q=10^599 and with R=10^11+1 it clears 10^598.                 QED

Nothing here asserts a branch is realizable: an excluded (c,h,square) simply
cannot occur, and the check bounds r from below, never h alone from above.
"""
from functools import cache
from math import gcd, isqrt

B = 10**2400
R = 10**8+1          # frozen roughness; Rough.py certifies 10^10+1 and 10^11+1
TAX = 10**56

p, s = 31, 3229
A = (31**269-1)//(30*s)
C = (s**103-1)//3228
X = p**268*s**102
L = X*A*C

@cache
def phi(n):
    return sum(gcd(j,n)==1 for j in range(1,n+1))

@cache
def root(n,e):
    """Floor e-th root by bounded integer Newton; no float, no rounding."""
    if e==1: return n
    if e==2: return isqrt(n)
    x=1<<((n.bit_length()+e-1)//e)
    while True:
        y=((e-1)*x+n//x**(e-1))//e
        if y>=x: return x
        x=y

def blocks(R0=10**8+1):
    """Check H2,H3 up to R0 from the defining geometric sums."""
    for Z,ell in ((A,269),(C,103)):
        assert gcd(Z,ell)==1 and Z%2 and isqrt(Z)**2!=Z
        for t in range(2,1000):
            if R0**t>Z: break
            assert root(Z,t)**t!=Z
        else: raise AssertionError
        assert all(Z%t for t in range(1+2*ell,R0,2*ell))   # r=1 mod 2*ell
    assert gcd(A,C)==1 and gcd(X,A*C)==1

def internal(Q,Z,R=R):
    """None means '(c,h,square)' is impossible; a tuple means 'not excluded'."""
    c=1
    while R**c<=Z:
        for square in (False,True):
            if square and c%2==0: continue      # Z=r^c*k would be a square
            mass=R if not square else R**2      # k>=R resp. k>=R^2
            if mass>Z: continue
            upper=root(Z//mass,c)               # (2)
            layer=1 if square else R            # extra factor from ker(k)
            budget=B//(L*TAX*R*layer*Q)         # (1)
            h=c+2 if c%2==0 else c+1            # h even, h>c
            while R**(h-c)<=budget:
                hi=min(upper,root(budget,h-c))
                if hi>=R and (hi+1)**phi(h+1)>=Q:  # (3)
                    return (c,h,square,hi)
                h+=2
        c+=1
    return None

def sufficient(Q,R=R):
    """True if every configuration with that Q is impossible (q>max(A,C) only)."""
    if Q<=max(A,C): return False   # inside a block: this lemma says nothing
    if not 2*L*Q*Q>3*B: return False   # external emitter not yet excluded
    return all(internal(Q,Z,R) is None for Z in (A,C))

def cutoff(R=R):
    d=446          # below this the external-emitter term is not yet decisive
    while not sufficient(10**d,R): d+=1
    return d

if __name__=='__main__':
    import sys
    assert __debug__
    blocks()
    R2=10**11+1 if '--rr' in sys.argv else (10**10+1 if '--r' in sys.argv else R)
    d=[a for a in sys.argv[1:] if a.isdigit()]
    if d:
        assert sufficient(10**int(d[0]),R2), 'cutoff not reached'
        print('every Euler prime outside A,C is < 10^%s (R=%d)'%(d[0],R2))
    else:
        print('cutoff R=%d is 10^%d'%(R2,cutoff(R2)))
