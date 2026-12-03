"""Two unrestricted-size authenticated unramified targets. Price every ordinary and nonlinear Euler row jointly.
The finite rebate enumeration is independent of the discovered V22 trees.
"""
from pathlib import Path
from math import gcd,prod,isqrt
from fractions import Fraction
from functools import cache
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from LargeOrder import R,lift,possible,registry

@cache
def fermat(r):return pow(2,r-1,r)==1

@cache
def root(x,e):
    if e==2:return isqrt(x)
    n=1<<((x.bit_length()+e-1)//e)
    while True:
        m=((e-1)*n+x//n**(e-1))//e
        if m>=n:return n
        n=m

def minexp(d,order):
    if order=='square':return 2 if d==3 else 0
    if order=='ordinary':return max(d-1, (5+d-1)//d*d-1) if d%2 and d>=5 else 8 if d==3 else 0
    if d%4==0:return 0
    n=d if d%2==0 else 2*d
    return n-1 if n>=6 else 5 # d=2; minimal 6

@cache
def risky(p,degree,top,cap,kind):
    # e>=degree: r^e < p^(degree*j) forces r<p^j (one representative).
    assert p>cap.bit_length()+1
    out=set()
    for d in range(2,cap.bit_length()+2):
        if (p-1)%d:continue
        e=minexp(d,kind)
        if not e or e>cap.bit_length():continue
        upper=root(cap,e)
        if upper<3:continue
        for j in range(1,top+1):
            roots=lift(p,d,j); n=p**j
            if min(roots)>upper:break
            limit=min(upper,root(n**degree-1,e));out.update(r for r in roots if r<=limit and possible(r,()))
    return out

def square_both(p,t,g,k,cap):
    # A discounted square must satisfy r < M. Both orders are exactly 3.
    if (p-1)%3 or (t-1)%3:return set()
    upper=isqrt(cap); found=set()
    for j in range(1,g+1):
        a=p**j;xs=lift(p,3,j)
        if min(xs)>upper:break
        for v in range(1,k+1):
            b=t**v;ys=lift(t,3,v)
            if min(ys)>upper:break
            inv=pow(a,-1,b)
            for x in xs:
                for y in ys:
                    r=x+a*((y-x)*inv%b)
                    if r<=upper and possible(r,()):found.add(r)
    return found

def losses(p,t,g,k,cap,ex,have_euler):
    reb={}; nonlinear=Fraction(1); worst=None
    for kind in (('square','ordinary','euler') if not have_euler else ('square','ordinary')):
        degree=2 if kind=='square' else 4
        suspects=risky(p,degree,g,cap,kind)|risky(t,degree,k,cap,kind)
        if kind=='square':suspects=suspects|square_both(p,t,g,k,cap)
        for r in suspects-set(ex):
            if kind=='euler' and r%4!=1:continue
            es=(2,) if kind=='square' else (range(4,cap.bit_length()+1,2) if kind=='ordinary' else range(5,cap.bit_length()+1,4))
            for e in es:
                if (r.bit_length()-1)*e>=cap.bit_length():break
                cost=r**e
                if cost>cap:break
                z=(cost*r-1)//(r-1);j=R.C.valuation(z,p);v=R.C.valuation(z,t)
                if j>g or v>k:continue
                den=(p**j*t**v)**2
                if den<=cost:continue
                # Rebate certification only: a Fermat failure rules out a prime;
                # a pass merely retains the full possible loss for that integer.
                if not fermat(r):break
                rr=Fraction(den,cost)
                if kind=='euler':
                    if rr>nonlinear:nonlinear=rr;worst=(r,e,j,v)
                else:reb[r]=max(rr,reb.get(r,1))
    return prod(reb.values(),start=Fraction(1)),nonlinear,worst,len(reb)

def linear_cap(rows,p,t,g,k,external,budget):
    # q is exterior, or divides one paid block Z. At q=-1 mod M its
    # complementary divisor must be the POSITIVE class -Z mod M.
    blocks=[R.C.sigma(r,e) for r,e in rows.items()]
    maxloss=1
    for j in range(g+1):
        for v in range(k+1):
            M=p**j*t**v
            if M==1:continue
            q0=2*M-1 # q=1 mod 4 forces the multiplier of 2M to be odd
            # ceil(M^2/q0) bounds the refund for every possible actual q.
            loss=(M*M+q0-1)//q0
            if loss<=maxloss:continue
            if q0<=external or any(q0*((-Z)%M or M)<=Z for Z in blocks):maxloss=loss
    return maxloss

def check(f,h):
    p,t=R.T,R.SECOND[f];rows={19:30,p:f,t:h}; assert all(registry()(r) for r in rows)
    X=prod(r**e for r,e in rows.items());out=prod(R.C.sigma(r,e) for r,e in rows.items());odd=out//gcd(out,2);D=odd//gcd(odd,X);cap=R.B//X
    g=f-R.C.valuation(out,p);k=h-R.C.valuation(out,t);assert min(g,k)>=0
    Y=p**g*t**k;has=any(e%2 for e in rows.values());eu=max((R.B//(X*D)),R.C.sigma(p,f),R.C.sigma(t,h))
    if Y**2<=cap:return {'kind':'no-headroom'}
    loss,nlin,worst,count=losses(p,t,g,k,cap,tuple(rows),has)
    ordinary=Fraction(X*Y**2,1)/loss
    # Linear q exterior or divides one genuine fixed-row output. Since actual
    # M|((q+1)/2), q/M^2 >= 1/M >= 1/q; no other Euler permitted.
    linear=ordinary if has else ordinary/linear_cap(rows,p,t,g,k,R.B//(X*D),cap)
    high=ordinary if has else ordinary/nlin
    return dict(f=f,h=h,rebate_bases=count,fixed_euler=has,ordinary_floor=len(str(ordinary.numerator//ordinary.denominator))-1,linear_floor=len(str(linear.numerator//linear.denominator))-1,nonlinear_floor=len(str(high.numerator//high.denominator))-1,closed=linear>R.B and high>R.B,high_closed=high>R.B)

if __name__=='__main__':
    assert __debug__
    for arg in sys.argv[1:]:
        f,h=map(int,arg.split(':'));print(json.dumps(check(f,h)),flush=True)
