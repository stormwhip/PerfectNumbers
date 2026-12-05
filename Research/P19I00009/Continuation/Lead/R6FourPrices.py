"""Exact joint (T,19,3,5) return bound on fixed Euler v3=18 low five heights.
For each underpriced ordinary prime power, its four exact valuations select a
CRT window.  The lcm of the mandatory index divisors bounds its exponent from
below.  Every omitted power therefore pays the posted product price.
"""
from functools import cache
from math import gcd,lcm,prod
from fractions import Fraction
from pathlib import Path
import json,sys,argparse
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'E')]
from H1Budget36 import E,FACTORS,mandatory_five
from H1ZeroMarket import roots19,max_power
from H1ZeroMarketPositive import crt,floor_root,sieve_window,sieve_primes
from H1LocalSupport import tighten
from H1ForcedGuard import guard
P=E.P
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(20000)  # squared envelope has ~4800 digits

def probable(p):return pow(2,p-1,p)==1

@cache
def census(cap,J,H,A,C,L,K,D=1,U=None):
    hm=max_power(cap,3);T=P.T;assert hm+1<T
    ds=[d for d in range(3,hm+2,2) if (T-1)%d==0]
    # 19 return via order 1 (LTE), or order 3/9 and lifting with v19(h+1).
    qr=[(0,1,1,(0,))]
    for b in range(1,H+1):
        if 19**b<=hm+1:qr.append((b,19**b,19,(1,)))
        for d in (3,9):
            for r in range(b):
                if d*19**r>hm+1:break
                qr.append((b,d*19**r,19**(b-r),roots19(d,b-r)))
    bs=set(); ct=0
    for j in range(J+1):
        m=T**j
        if j:
            tr=[(d,P.roots(d,j)) for d in ds];tr=[(d,x) for d,x in tr if min(x)**(d-1)<=cap];ds=[d for d,x in tr]
        else:tr=[(1,(0,))]
        for d,xs in tr:
            for b,k,n,ys in qr:
                for a in range(A+1):
                    if 3**a>hm+1:break
                    for c in range(C+1):
                        u=lcm(d,k,3**a,5**c)-1
                        if not 2<=u<=hm:continue
                        bound=min(cap*cap,(m*19**b*L**a*K**c)**4-1)
                        # Cheapest admissible p is >=3 and every CRT lift >= x,y.
                        if (max(3,min(xs),min(ys)).bit_length()-1)*2*u>=bound.bit_length():continue
                        top=floor_root(bound,2*u)
                        for x in xs:
                            if x>top:continue
                            for y in ys:
                                if y>top:continue
                                s=crt(x,m,y,n);step=m*n
                                for w,v in ((a,3),(c,5)):
                                    if w:s=crt(s,step,1,v);step*=v
                                s+=max(0,(3-s+step-1)//step)*step
                                if s>top:continue
                                count=1+(top-s)//step;ct+=count
                                assert ct<8_000_000
                                for p in (range(s,top+1,step) if count<12 else sieve_window(s,step,count,sieve_primes())):
                                    if U is not None and p**u>U and D%p:continue  # exterior candidate cannot afford the mandatory raw power
                                    if p not in bs and P.possible(p,()):
                                        # An exact composite witness suffices for rejection. The
                                        # probable-prime pass is only a superset, never a proof of p.
                                        if probable(p):bs.add(p)
    return bs,ct

def check(es,L,K):
    assert __debug__;E.FACTORS[18]=FACTORS[18];axis,=mandatory_five((18,));assert axis['scope']==[18,1,18] and axis['owner']==5 and axis['tail']==1370 and len(axis['open'])==174 and set(es)<=set(axis['open']);stats={}
    def combine(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,named):
        H,C=gaps[19],gaps[5];cap=P.B//X
        data=tighten(P,fixed,D,parity,parity,U,bans,(p for p in ps if p<L));assert data is not None
        bans,mins,_=data;ok=guard(P,fixed,mins,bans,ps)
        bs,ct=census(cap,J,H,A,C,L,K); stats[fixed[5]]=dict(bases=len(bs),terms=ct)
        prices=(P.T,19,L,K);caps=(J,H,A,C)
        @cache
        def den(v):return prod(k**(4*t) for k,t in zip(prices,v))
        # Relax cross-owner caps: each required row costs its least normalized
        # mass, each optional row costs min(1, least normalized mass).
        factor=Fraction(1)
        for p in sorted((bs|mins.keys())-fixed.keys()-set(bans)):
            required=p in mins;u=mins.get(p,2);w=p**u;lim=U*p**parity[p] if required else U if D%p else cap
            best=None if required else Fraction(1);d=p-1
            while w<=lim:
                j=P.return_t(p,u);a=P.return_3(p,u);b=P.val(u+1,19) if p%19==1 else 0
                if p%19!=1 and pow(p,u+1,19)==1:b=P.val(P.R.C.sigma(p,u),19)
                c=P.val(u+1,5) if p%5==1 else 0;v=(j,b,a,c)
                if all(i<=g for i,g in zip(v,caps)) and (best is None or w*w*best.denominator<den(v)*best.numerator):
                    if all(pow(p,u+1,q*d)!=1 for q in bans) and all(pow(p,u+1,q**(t+1)*d)!=1 for q,t in gaps.items()) and (required or ok(p,u)):
                        best=Fraction(w*w,den(v))
                u+=2;w*=p*p
            if best is None:return Fraction((P.B+1)**2,X**2*P.T**(4*J)*L**(4*A))
            factor*=best
        return factor*19**(4*H)*K**(4*C)
    out=E.run(18,es,cutoff=L,combine=combine);return dict(out,stats=stats,K=K)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('es',type=int,nargs='*',default=[6,10,12]);p.add_argument('--L',type=int,default=151);p.add_argument('--K',type=int,default=4096);a=p.parse_args();print(json.dumps(check(a.es,a.L,a.K)),flush=True)
