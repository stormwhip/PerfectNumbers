"""True r=r0+Mx, k=k0+My, r^a*k=Z: use one extra M-adic digit to cut rectangles."""
from math import gcd
from functools import cache

def floors(n,m,a,b):
    # sum_{x=0}^{n-1} floor((a*x+b)/m), all arguments nonnegative
    ans=0
    while True:
        qa,a=divmod(a,m);qb,b=divmod(b,m);ans+=qa*n*(n-1)//2+qb*n
        if a*n+b<m:return ans
        n,b=divmod(a*n+b,m);a,m=m,a

def box(Z,a,M,r0,lo,hi,R,stats):
    k0=Z*pow(r0,-a,M)%M; inv=pow(r0,-a,M)
    # Modulo M^2: r0^a*y+a*r0^(a-1)*k0*x == (Z-r0^a*k0)/M mod M
    b=((Z-r0**a*k0)//M)*inv%M;d=(-a*k0*pow(r0,-1,M))%M
    def count(x0,x1,y0,y1):
        # sum_{x=x0}^{x1} (# y in [y0,y1] in affine residue)
        n=x1-x0+1;q0,t0=divmod(b+d*x0-y0,M);q1,t1=divmod(b+d*x0-y1-1,M)
        return (q0-q1)*n+floors(n,M,d,t0)-floors(n,M,d,t1)
    xl=(lo-r0)//M;xh=(hi-r0)//M
    def sub(i,j):
        if i>j:return
        x=r0+M*i;z=r0+M*j;kl=max(R,(Z+z**a-1)//z**a);kh=Z//x**a
        ya=(kl-k0+M-1)//M;yb=(kh-k0)//M
        if ya>yb:return
        stats[0]+=1
        # If either side is short just check directly; a may be 1 or 2.
        if min(j-i,yb-ya)<60:
            if j-i<=yb-ya:
                for w in range(i,j+1):stats[1]+=1;assert Z%(r0+M*w)**a
            else:
                from math import isqrt
                for w in range(ya,yb+1):
                    stats[1]+=1;k=k0+M*w
                    if Z%k==0:
                        n=Z//k;r=n if a==1 else isqrt(n);assert not(r**a==n and x<=r<=z and r%M==r0)
            return
        if not count(i,j,ya,yb):stats[2]+=1;return
        mid=(i+j)//2;sub(i,mid);sub(mid+1,j)
    # Geometric partition so that the reverse end varies by at most a constant within a big box.
    while xl<=xh:
        j=min(xh,max(1,2*xl+1));sub(xl,j);xl=j+1
