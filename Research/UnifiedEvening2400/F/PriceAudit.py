"""Independent replay: corrected 11^16 ordinary/Euler-square price, without importing research code."""
from fractions import Fraction
from math import gcd,isqrt,prod

P=11; E=16; T=sum(P**k for k in range(E+1)); B=10**2400
D=59
assert __debug__
assert T-1==2**5*3*11*17*61*7321*6304673
factors=(2,3,11,17,61,7321,6304673)
assert all(all(u%v for v in range(2,isqrt(u)+1)) for u in factors)
g=next(g for g in range(2,100) if pow(g,T-1,T)==1 and all(pow(g,(T-1)//s,T)!=1 for s in factors)) # Lucas cert.
# Negative control at the actual pivot: non-Euler-linear supply really can occur.
q=14*T+11
assert q<2**64 and q%4==1 and q%T==11
u=q-1; s=0
while u%2==0: s+=1; u//=2
for a in (2,325,9375,28178,450775,9780504,1795265022):
    assert pow(a,u,q)==1 or any(pow(a,u*2**k,q)==q-1 for k in range(s))
H=sum(q**k for k in range(34)); assert (q+1)%T==12 and H%T==0 and H%(T*T)!=0
orders=[o for o in range(3,5101,2) if (T-1)%o==0]
assert 3**5100>B

def deficit(r,o,j):
    if r < 3 or r%2==0 or r in (7,11,19,T): return False
    if (r.bit_length()-1)*(o-1)>=(T**(2*j)).bit_length() or r**(o-1)>=T**(2*j): return False
    # Every true base is either prime or a square of a prime; reject only proven nonmembers.
    s=isqrt(r)
    if s*s==r: return True  # admitting all odd squares is conservative
    return pow(2,r-1,r)==1

def enumerate_losses():
    losses={}; witnesses=set()
    for o in orders:
        x=pow(g,(T-1)//o,T); roots=[pow(x,k,T) for k in range(1,o) if gcd(k,o)==1]
        # A loss requires r^(o-1)<T^(2j), so r<T^j. Only canonical representatives matter.
        # For high orders even the final cutoff is below T: compute each possible r's actual valuation.
        if o-1>=2*D:
            for r in roots:
                if not deficit(r,o,D): continue
                v=1;m=T*T
                while v<D and pow(r,o,m)==1: v+=1;m*=T
                if deficit(r,o,v): witnesses.add((r,o,v))
        else:
            m=T
            for j in range(1,D+1):
                for r in roots:
                    if deficit(r,o,j): witnesses.add((r,o,j))
                # Newton, pre-pruning only by the maximum final size. Higher lifts never decrease.
                nxt=[]
                for r in roots:
                    if (r.bit_length()-1)*(o-1)>=(T**(2*D)).bit_length(): continue
                    h=(pow(r,o,m*T)-1)//m
                    nxt.append(r+m*((-h*pow(o*pow(r,o-1,T),-1,T))%T))
                roots=nxt;m*=T
    for r,o,j in witnesses: losses[r]=max(losses.get(r,1),Fraction(T**(2*j),r**(o-1)))
    return witnesses,prod(losses.values(),start=Fraction(1))

w,F=enumerate_losses(); print('witnesses',sorted(w)); assert w=={(121,17,1)} and F==Fraction(T*T,121**16)
for f in (52,60):
    d=f-1; fixed=P**E*T**f; H=sum(T**k for k in range(f+1)); assert gcd(H,2*P*T)==1
    for alpha in (1,5):
        residual=[]; bounds=[]
        for i in range(d+1):
            qmin=max(5,2*T**i-1)
            # i=0 may use Euler-square as one ordinary atom; do not also take q^alpha.
            cost=fixed*(5 if not i else qmin**alpha)*T**(2*(d-i))/F
            if cost>B: continue
            m=T**i
            if i and fixed*H*qmin>B and H//qmin<(-H)%m: continue
            residual.append(i)
        print(f,'alpha',alpha,'open',residual)
        assert residual==(list(range(12,39)) if (f,alpha)==(52,1) else [])
print('PASS corrected scoped price and cofactor. No key closure.')
