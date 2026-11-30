"""Independent emptiness check for the affine cofactor slit in the no-3 external square role.
Minimum residue by first element + first element after each wrap, not floor sums.
Uses true colour cost, not Nielsen root estimate (no pruning by that estimate).
"""
from ColorCheck import losses,ordone
from math import gcd,isqrt
from functools import cache
X=7**906;A=(7*X-1)//6;B=10**2400;C=10**7

def minres(n,m,a,b):
    best=m
    while n and best:
        a%=m;b%=m
        if a>m//2:b=(b+(n-1)*a)%m;a=m-a
        best=min(best,b)
        if a==0:break
        crossings=(a*(n-1)+b)//m
        # First x after crossing t*m has residue (b-t*m) mod a for every t=1..crossings.
        n,m,a,b=crossings,a,-m,b-m
    return best

def iroot(n,k):
    if n<2:return n
    a=1<<((n.bit_length()+k-1)//k)
    while True:
        b=((k-1)*a+n//a**(k-1))//k
        if b>=a:return a
        a=b

def main(inside=False):
    roots=[None];u,v=2,4;z=7
    for j in range(1,907):
        roots.append((u,v));u,v=(a+z*(-((a*a+a+1)//z)*pow(2*a+1,-1,7)%7) for a in (u,v));z*=7
    d=losses([906])[906]**30*ordone(8,7);U=B**8*d.numerator;ct=0;depths=0
    for s in range(241,680):
        Y=7**s;Q=2*Y-1;V=7**(8*906+23*(906-s))*d.denominator;x=(U//(V*Q));K=iroot(x,30)+1
        assert A%5==2;H=isqrt(B//(X*Q*(1 if inside else A*C)));D=3*B//(2*X*A*C*Q**2);E=3*B//(2*X*A*Q**2);cnum=V*Q**16*2**8;cden=U*3**8;anyhere=False
        for j in range(1,min(906-s,254 if inside else 906)+1):
            z=7**j
            if not inside and z>D:break
            if cnum>cden*z**15:continue
            M=min(z,Y);maxr=min(H,z*K-1);W=iroot(cden*z**15//cnum,15)
            if not inside:
                W=min(W,D//z)
                if X*A*Y**4>B:W=min(W,isqrt(E//z))
            W=min(W,(maxr**2+maxr+1)//(Q*z))
            if W<1:continue
            for b in roots[j]:
                h=6*z;r=b+z*((5-b)*pow(z,-1,6)%6)
                if inside:
                    g=gcd(h,1814)
                    if (1-r)%g:continue
                    r+=h*((1-r)//g*pow(h//g,-1,1814//g)%(1814//g));h*=1814//g
                if r>maxr:continue
                n=(maxr-r)//h+1;alpha=-(h//z)*(2*r+1);beta=-((r*r+r+1)//z);m=minres(n,M,alpha,beta);assert m>W,(s,j,m,W);ct+=1;anyhere=True
        depths+=anyhere
    print('inside',inside,'s=241..679; depths needing slit, complete intervals',depths,ct,flush=True)
if __name__=='__main__':
    import sys
    assert __debug__;assert all(minres(n,m,a,b)==min((a*i+b)%m for i in range(n)) for n in range(1,18) for m in range(1,32) for a in range(-3,42,3) for b in range(-9,28,5));main('--inside' in sys.argv)
