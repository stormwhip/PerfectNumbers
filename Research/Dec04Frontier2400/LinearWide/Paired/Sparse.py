"""Exclude the two-prime shape of the Euler-containing block in the linear fiber."""
from collections import Counter
from functools import cache
from math import gcd, isqrt
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'HighBlocks'))
from VerifyJoint import A,B,C,P,R,S,X,crt,lifted,divisors
Y=X//S

def need(ok,msg):
    if not ok:raise ValueError(msg)

@cache
def low(Z):
    other=C if Z==A else A
    # 40th powers, raw 2^297 loss at scale 20; fixed price includes entire Z.
    return X**40*Z**40*other**5*10**1680

H=B**40*2**594

def over(Z,remaining,topup=1):
    return low(Z)*remaining**78*topup**40>H

@cache
def returns_P(t):
    return tuple(x for d in (3,5,15) for x in lifted(P,d,t))

@cache
def roots_power(c,z,j):
    """All simple unit roots of r**c == -z (mod S**j), for 1<=c<=149."""
    need(1<=c<=149 and j>=1,'root scope')
    if j==1:return tuple(v for v in range(1,S) if (pow(v,c,S)+z)%S==0)
    mod=S**(j-1); mm=mod*S;rs=[]
    for v in roots_power(c,z,j-1):
        rem=(pow(v,c,mm)+z)%mm;need(rem%mod==0,'bad lift seed')
        w=v+mod*((-rem//mod)*pow(c*pow(v,c-1,S),-1,S)%S)
        need((pow(w,c,mm)+z)%mm==0,'bad root');rs.append(w)
    return tuple(rs)


def all_S_axis(Z,ell,limit,stats):
    # At j>0, -Z is not of odd order mod S. Thus r has even order there.
    need(pow(-Z,807,S)!=1,'even order not forced')
    need(Z%4==3 or pow(-Z,(S-1)//2,S)==S-1,'c odd not proved')
    for j in range(1,limit+1):
        # For each true P-flow a, the shifted primitive height is >=a-1;
        # Nielsen supplies r>=P**(a-3), including shift 1 (r<10**1000).
        # At least one bare unit remains since h>c. The relaxed price is
        # nonincreasing in a. All nonexcluded classes dominate the first a.
        # Monotone: raising v by one divides the price by P^78 and
        # increases the top-up by at most P^40. Locate the exact boundary.
        lo,hi=-1,269
        while hi-lo>1:
            mid=(lo+hi)//2
            if over(Z,Y//(S**j*P**mid),P**max(0,mid-3)):lo=mid
            else:hi=mid
        if hi==269:continue
        a=hi
        need(a>=4,'order-one primitive incorrectly lifted')
        t=a-1; lb=max(R,P**(a-3)); m=S**j; pp=P**t
        for c in range(1,150,2):
            if (2*m-1)*lb**c>Z:break
            # q>=2*m-1 and q= -1 mod m (not an exactness restriction).
            maxr=(Z//(2*m-1)) if c==1 else isqrt(Z//(2*m-1))
            s=2*ell*m*pp
            need(s*s>Z,'direct/reciprocal singleton guard')
            for u in returns_P(t):
                for v in roots_power(c,Z,j):
                    r=crt(crt(1,2*ell,u,pp),2*ell*pp,v,m)
                    need(r%s==r and gcd(Z*r,s)==1,'bad paired class')
                    stats['axis_classes']+=1
                    # Below sqrt(Z) at most r; above sqrt(Z) at most Z/r.
                    for rr in (r,):
                        need(not (lb<=rr<=maxr and Z%rr**c==0 and (Z//rr**c+1)%m==0),'direct divisor')
                    y=Z*pow(r,-1,s)%s
                    if 0<y<=isqrt(Z) and Z%y==0:
                        rr=Z//y
                        need(not(lb<=rr<=maxr and Z%rr**c==0 and (Z//rr**c+1)%m==0),'reciprocal divisor')
            stats['axis_shapes']+=1


def origin(Z,ell,bmax,stats):
    need(over(Z,Y//S**bmax),'pure S cap inadequate')
    # A true joint-return partner has the frozen joint product bound.
    top=max(P**a*S**b for a in range(1,269) for b in range(1,bmax+1)
            if 10**4*(2*ell*P**a*S**b)**3<=Z)
    need(over(Z,Y//top),'joint cap inadequate')
    a=next(v for v in range(269) if not over(Z,Y//P**v))
    t=a-1; mod=2*ell*P**t
    for u in returns_P(t):
        rs=crt(1,2*ell,u,P**t);stat=[]
        need(not divisors(Z,mod,rs,stat,fast=True),'pure P divisor')
        stats['origin_bins']+=stat[0][0];stats['origin_lines']+=stat[0][1]
    return a


def run():
    need(__debug__ and gcd(A,C)==gcd(X,A*C)==1 and X*R**150>B and max(A,C)<10**1000,'scope')
    need(X==P**268*S**102 and (P**269-1)==30*S*A and (S-1)*C==S**103-1,'prefix')
    need(150<P**2 and 150<S and S-1==4*807,'LTE length')
    need(C%4==3 and C%S==C%P==1 and pow(-1,15,P)!=1,'C sign/order')
    need([d for d in range(1,151,2) if (S-1)%d==0]==[1,3],'S orders')
    stats=Counter(); origins=[]
    for Z,ell,bmax,jcap in ((A,269,29,29),(C,103,26,27)):
        origins.append(origin(Z,ell,bmax,stats));all_S_axis(Z,ell,jcap,stats)
    # C: Euler P-axis, i<64, partner S-only flow <=26 by CHGN. That flow
    # is primitive cubic. Exact least Hensel-CRT representative supplies the
    # unpaid parity unit. Check the weakest i=63 in each b.
    for b in range(27):
        lb=R if not b else max(R,min(crt(1,206,v,S**b) for v in lifted(S,3,b)))
        need(over(C,Y//(P**63*S**b),lb),'C P-axis price')
    # C both positive: neither target receives partner flow. Use all cells
    # not already removed by the historical 2/7 position theorem.
    cells=[(i,j) for i in range(1,64) for j in range(1,28) if (412*P**i*S**j)**7<=C**2]
    M=max(P**i*S**j for i,j in cells);need(over(C,Y//M),'C mixed price')
    return dict(origin_first_P_depths=origins,C_historical_mixed=len(cells),**stats)

if __name__=='__main__': print('PASS',run())
