"""Exact batch price for a forced prime pivot; standalone stdlib, no optimisation solver.
Even ordinary atoms plus the one potential Euler-square atom. Discovery may supply
Pratt certificates, never a probable-prime status. See Proof.md for the relaxation.
"""
from functools import cache
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
ORDER=(19,7,11,31,13,3,5,17)
B=10**2400
LIMIT=5100

def check(v,msg):
    if not v: raise ValueError(msg)

def G(x,h): return (x**(h+1)-1)//(x-1)

def vp(a,p):
    n=0
    while a%p==0: a//=p;n+=1
    return n

def iroot(a,h):
    if h==1:return a
    if h==2:return isqrt(a)
    x=1<<((a.bit_length()+h-1)//h)
    while True:
        y=((h-1)*x+a//x**(h-1))//h
        if y>=x:return x
        x=y

def primes(certs):
    @cache
    def prime(n):
        if n<10000:return n>=2 and all(n%d for d in range(2,isqrt(n)+1))
        g,fs=certs[str(n)]; fs=[(int(u),k) for u,k in fs]
        return (all(k>0 and prime(u) for u,k in fs) and len(set(u for u,k in fs))==len(fs)
                and prod(u**k for u,k in fs)==n-1 and pow(g,n-1,n)==1
                and all(gcd(pow(g,(n-1)//u,n)-1,n)==1 for u,k in fs))
    return prime

def possible_atom(r,excluded):
    if r<3 or r%2==0 or r in excluded:return False
    x=isqrt(r)
    if x*x==r:
        # In even prefixes both fixed primes are unavailable as Euler.
        if x in excluded or x%4!=1:return False
        r=x
    return all(r%u or r==u for u in (3,5,7,11,13,17,19,23,29,31,37)) and pow(2,r-1,r)==1

@cache
def bound(h):return iroot(B,h)

def loss_table(t,g,cap,w,excluded):
    orders=[o for o in range(3,LIMIT+1,2) if (t-1)%o==0]
    check(t>=3 and t%2==1 and 3**(LIMIT-1)>B,'atom length cap')
    # LTE index shifts: one extra t factor in the length costs at least
    # t-1 exponent units. At order one these are the whole price.
    check(3**min(t-1,LIMIT) >= t**w or t>LIMIT, 'unpaid LTE index shift')
    check(w>0 and all(w<=o-1 for o in orders),'enumeration not complete at this weight')
    out=set()
    for o in orders:
        h=o-1; top=min(bound(h),iroot(t**(w*cap)-1,h)); x=pow(g,(t-1)//o,t)
        check(pow(x,o,t)==1 and all(pow(x,o//u,t)!=1 for u in range(2,o+1) if o%u==0 and all(u%a for a in range(2,isqrt(u)+1))),'order')
        z=1; roots=[]
        for k in range(1,o):
            z=z*x%t
            if gcd(k,o)==1 and z<=top:roots.append(z)
        m=t
        for j in range(1,cap+1):
            if not roots:break
            nxt=[]
            for r in roots:
                if m>top or j==cap:
                    # From here only unchanged representatives can survive. Test the
                    # true capped depth rather than erroneously requiring depth j+1.
                    v=j
                    if v<cap and pow(r,o,t**(v+1))==1:
                        lo=v+1;hi=cap+1
                        while lo+1<hi:
                            mid=(lo+hi)//2
                            if pow(r,o,t**mid)==1:lo=mid
                            else:hi=mid
                        v=lo
                    if r**h<t**(w*v) and possible_atom(r,excluded):out.add((r,h,v))
                else:
                    if r**h<t**(w*j) and possible_atom(r,excluded):out.add((r,h,j))
                    u=(pow(r,o,m*t)-1)//m
                    y=r+m*(-u*pow(o*pow(r,o-1,t),-1,t)%t)
                    if y<=top:nxt.append(y)
            m*=t;roots=nxt
    return sorted(out)

def correction(table,t,w,d):
    losses={}
    for r,h,v in table:
        ratio=Fraction(t**(w*min(v,d)),r**h)
        losses[r]=max(losses.get(r,1),ratio)
    return prod(losses.values(),start=Fraction(1))

def strip(a,p):
    while a%p==0:a//=p
    return a

def blocks(p,e,t,f):
    # Each individual cyclotomic block can rule out an internal position. Do not
    # assume distinct blocks are coprime; the paid odd output is their product.
    bs=[]
    for b,h in ((p,e),(t,f)):
        phi={}
        for n in range(1,h+2):
            if (h+1)%n:continue
            phi[n]=(b**n-1)//prod(z for k,z in phi.items() if n%k==0)
            if n>1:
                v=strip(strip(phi[n],p),t)
                if v>1:bs.append((v,n,b))
    return bs

def lowest(r,m):return r%m or m

def possible_internal(z,n,b,t,i,Q):
    if z<Q:return False
    # If q does not divide n, ord_q(b)=n. q|n is separately retained.
    if n>=Q:return True
    m=t**i;s=4*m
    # q=1 mod 4, -1 mod m. Extend by q=1 mod n by noncoprime CRT.
    a=(2*m-1)%s;u=gcd(s,n)
    if (1-a)%u:return False
    h=n//u;a+=s*((1-a)//u*pow(s//u,-1,h)%h);s*=h
    a=lowest(a,s)
    if a>z or gcd(a,s)!=1:return False
    c=lowest(z*pow(a,-1,s),s);q0=a+s*max(0,(Q-a+s-1)//s)
    if q0*c>z:return False
    if q0*(c+s)>z:return z%c==0 and (z//c)%s==a%s
    return True

def outside_allowed(X,D,bs,t,i,d,w,F,Q):
    """Exterior linear Euler: its unique incoming ordinary row has one owner.
    Compare valuation, exact output product and emitter excess separately.
    """
    if X*D*Q>B:return False
    if not i:return True  # do not claim reductions at unexamined zero-depth cases
    for j in range(d-i+1):
        y=t**j;Z=t**(i+j)
        if 3*B*F.numerator<2*X*Q**2*t**(w*(d-i-j))*y*F.denominator:continue
        raw=2*X*D*Q**2*y
        if raw<=3*B:return True  # unowned source
        for z,n,b in bs:
            other=D//z
            # If r|z, gcd-refine a bound K on r^v_r(other) (multiple
            # intersections allowed), *without* guessing the internal prime.
            rem=other
            while (u:=gcd(z,rem))>1:rem//=u
            K=other//rem
            if raw>3*B*z*K:continue
            if b!=t:return True
            # r^v_r(z) | t^n-1; the least multiple exponent making
            # t^(i+j+1)|W may be much smaller than f+1 on split blocks.
            W=t**(n*((i+j+1+n-1)//n));delta=W//Z
            # GeneralizedBackEdge (1): r^(h-v_r(z)) > Z/[H(delta+4)],
            # H=max(1,W/q); other blocks may have paid at most K more.
            if X*D*Q*Z*min(Q,W)>=B*K*W*(delta+4):continue
            return True
    return False

def fibers(p,e,t,fs,g,w):
    check(p in ORDER and e>=2 and e%2==0 and t!=p,'ordinary root required')
    check(t>LIMIT or 3**(2*t-6)>=t**w, 'Euler high-exponent reservation')
    banned=set(ORDER[:ORDER.index(p)]);A=G(p,e);a=vp(A,t);check(a>0,'unforced pivot')
    table=loss_table(t,g,max(fs)-a,w,banned|{p,t}); output={}
    for f in fs:
        check(f>=a and f%2==0,'even prefix required');d=f-a;X=p**e*t**f;S=A*G(t,f);bs=blocks(p,e,t,f);D=prod(z for z,n,b in bs)
        check(D==strip(strip(S,p),t) and gcd(D,p*t)==1,'paid blocks');F=correction(table,t,w,d)
        # The square atom is retained if i=0. If i>0 its order is one and
        # any positive length valuation k costs alpha-5>=2*t**k-6.
        # The linear Euler factor takes i, all atoms together take d-i.
        outcomes=[]
        for alpha in (1,5):
            rem=[]
            for i in range(d+1):
                Q=max(5,2*t**i-1)
                if X*(Q**alpha if i else Q)*t**(w*(d-i))*F.denominator>B*F.numerator:continue
                # All atom outputs also multiply the fixed sigma product. Strip all
                # prefix support (p-column loss at most p^e, exact atom t-loss
                # t^(d-i)); do not multiply this inequality by the input price.
                if X*D*t**((w-1)*(d-i))*F.denominator>B*p**e*F.numerator:continue
                inner=any(possible_internal(z,n,b,t,i,Q) and X*D*Q**alpha<=B*z for z,n,b in bs) if alpha==1 else any(possible_internal(z,n,b,t,i,Q) for z,n,b in bs)
                # For higher Euler do not use a per-block overlap bound if blocks
                # share prime factors. XQ^alpha always disjoint.
                if X*Q**alpha>B:inner=False
                outer=X*D*Q**alpha<=B
                if outer and alpha==1:outer=outside_allowed(X,D,bs,t,i,d,w,F,Q)
                if inner or outer:rem.append([i,int(inner)+2*int(outer)])
            outcomes.append(rem)
        output[str(f)]={'remaining':outcomes}
    return table,output
