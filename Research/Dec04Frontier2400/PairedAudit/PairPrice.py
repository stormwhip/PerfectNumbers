"""Audit two-target row refunds with independently generated primitive Teichmuller lifts and reverse CRT."""
from pathlib import Path
import sys,json
from math import gcd,isqrt,prod
from fractions import Fraction
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent));from Domains import B,T,S,vp

@cache
def primitive(p,d):
    fac=[k for k in range(2,d+1) if d%k==0 and all(k%t for t in range(2,isqrt(k)+1))];assert (p-1)%d==0
    for b in range(3,10000):
        a=pow(b,(p-1)//d,p)
        if all(pow(a,d//k,p)!=1 for k in fac):break
    else:raise AssertionError('no generator')
    return tuple(pow(a,k,p) for k in range(1,d+1) if gcd(k,d)==1)
@cache
def roots(p,d,j):
    if j==1:return primitive(p,d)
    n=p**j;prev=roots(p,d,(j+1)//2)
    return tuple((x-(pow(x,d,n)-1)*pow(d*pow(x,d-1,n),-1,n))%n for x in prev)

def check(f,h,owners=(),detail=False,add=()):
    p,t=T,S[f];ex={19:30,p:f,t:h,**dict(add)};X=prod(q**e for q,e in ex.items());cap=B//X;rows=[(q**(e+1)-1)//(q-1) for q,e in ex.items()];out=prod(rows);D=out//(out&-out);D//=gcd(X,D)
    g=f-vp(out,p);k=h-vp(out,t);Y=p**g*t**k;has=any(e%2 for e in ex.values());assert min(p,t)>cap.bit_length()+1
    if Y**2<=cap and not detail:return None
    regrets={};eu=Fraction(1)
    def classify(r,kind):
        nonlocal eu
        if r in ex or r in owners or r<3 or not r%2 or any(r!=b and r%b==0 for b in range(3,47,2)) or pow(2,r-1,r)!=1:return
        if kind=='E' and r%4!=1:return
        e,step=(2,2) if kind=='S' else (4,2) if kind=='O' else (5,4)
        while (cost:=r**e)<=cap:
            z=(cost*r-1)//(r-1);u,v=vp(z,p),vp(z,t)
            if u<=g and v<=k and (mat:=p**u*t**v)**2>cost:
                loss=Fraction(mat*mat,cost)
                if kind=='E':eu=max(eu,loss)
                else:regrets[r]=max(regrets.get(r,1),loss)
            if kind=='S':break
            e+=step
    for kind in ('S','O') if has else ('S','O','E'):
        cand=set();depths={}
        for z,top in ((p,g),(t,k)):
            # Independently enumerate every possible exponent once to get the minimum at each order.
            exps=[2] if kind=='S' else range(4,cap.bit_length()+1,2) if kind=='O' else range(5,cap.bit_length()+1,4)
            deg=2 if kind=='S' else 4
            for d in range(2,min(cap.bit_length()+2,z)):
                if (z-1)%d:continue
                e=next((e for e in exps if (e+1)%d==0),0)
                if not e or 3**e>cap:continue
                for j in range(1,top+1):
                    n=z**j;rs=roots(z,d,j)
                    if min(rs)**e>cap:break
                    if kind=='S':depths[z,j]=rs
                    for r in rs:
                        if r**e<=min(cap,n**deg-1):cand.add(r)
        if kind=='S':
            for (z,u),xs in depths.items():
                if z!=p:continue
                for (zz,v),ys in depths.items():
                    if zz!=t:continue
                    a=p**u;b=t**v;inv=pow(b,-1,a)
                    for x in xs:
                        for y in ys:
                            r=y+b*((x-y)*inv%a)
                            if r*r<=cap:cand.add(r)
        for r in cand:classify(r,kind)
    price=Fraction(X*Y**2,1)/prod(regrets.values());refund=1
    if not has:
        for u in range(g+1):
            for v in range(k+1):
                m=p**u*t**v
                if m==1:continue
                qmin=2*m-1;ext=B//(X*D);weak=any(Z>=qmin*((-Z)%m or m) for Z in rows)
                if qmin<=ext or weak:refund=max(refund,-(-m*m//qmin))
    if detail:return price,refund,eu
    floor=lambda x:len(str(x.numerator//x.denominator))-1
    return dict(f=f,h=h,ordinary=floor(price),linear=floor(price/refund),high=floor(price/eu),loss_bases=len(regrets),closed=min(price/refund,price/eu)>B)
if __name__=='__main__':
    for arg in sys.argv[1:]:print(json.dumps(check(*map(int,arg.split(':')))),flush=True)
