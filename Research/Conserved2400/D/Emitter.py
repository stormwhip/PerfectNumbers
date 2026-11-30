"""Canonical 31:268. No factorization, floating point or probabilistic acceptance."""
from math import gcd,isqrt
B=10**2400;p=31;s=3229;X=p**268*s**102;A=(p**269-1)//(30*s);C=(s**103-1)//3228;D=A*C;L=X*D;R=10**8+1

def root(n,k):
    a=0;b=1<<((n.bit_length()+k-1)//k)
    while b-a>1:
        t=(a+b)//2
        if t**k>n:b=t
        else:a=t
    return a

def verify_blocks():
    assert gcd(A,C)==gcd(X,D)==1
    for Z,l in [(A,269),(C,103)]:
        assert gcd(l,Z)==1 and isqrt(Z)**2!=Z and pow(2,Z-1,Z)!=1
        # Nontrivial prime power? Every possible prime base >10^8.
        for k in range(2,1000):
            if R**k>Z:break
            assert root(Z,k)**k!=Z
        else:raise AssertionError
        for f in range(1+2*l,R,2*l):assert Z%f

# On one-time exterior Euler, each AT LEAST ONE emitter is either exterior or in Z.
# The other nonsquare block needs an unshared >=R ordinary completion; Z/p^c>=R.
# If c=1, r^(h-c)>=sqrt(2q/3); if c>=2, r^c<=Z/R.
# For c>=2 bound r^c further: if Z/r^c is square then Z has odd r-valuation;
# this alternative is not used.
H=max(A,C)
def old(m):return m>=10**645
def mass(q):
    if q<=H:return False # q outside
    if 2*L*q*q<=3*B:return False # outside emitter
    if 2*L**2*R**2*q**3<=3*B**2:return False # c=1
    return 2*L*R**2*q*q>3*B*H # c>=2

def run():
    verify_blocks(); coords=[(i,j,p**i*s**j) for i in range(1,269) for j in range(1,102)]
    cut=[(i,j) for i,j,m in coords if mass(2*m-1)];prior=[(i,j) for i,j,m in coords if old(m)];assert set(prior)<=set(cut)
    print('mass cutoff q >= 10^',next(k for k in range(700) if mass(10**k)), 'double positive, exact old/mass/delta',len(prior),len(cut),len(cut)-len(prior));print('first additions',sorted(set(cut)-set(prior))[:12]);return set(cut)
if __name__=='__main__':assert __debug__;run()
