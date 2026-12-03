"""Exterior large square supplier: direct joint q/P/S cubic CRT, without a block cofactor."""
from pathlib import Path
from functools import cache
from fractions import Fraction
from math import isqrt,gcd
import sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from CubicSupplier import residues,crt,invbase,combine,primitive,valuation,P,S,X,D,B,Y

def possible(q,M,K=85,seven=False):
    if (q-1)%3:return False,None
    us=primitive(q,3)
    if us is None:return True,'generator'
    # q * r² * X D | N, r external ordinary, q external Euler distinct.
    maxt=isqrt(B//(X*D*q));rough=10**8+1;ia,jb=valuation(M,P),valuation(M,S)
    from FixedEuler import reserve
    ratio=Fraction(B**40*2**594,reserve(seven)*X**40*D**5*(Y//M)**78*q**40*10**(40*K));den,num=ratio.denominator,ratio.numerator
    # A precomputed rapid conservative upper for r <= (ratio*g^78)^(1/80).
    # Since 78/80 < 1, r/(qg) decreases with g, making a one-unit CRT test possible.
    for b in range(102-jb):
        ss=S**b;sb=q*ss;ls=[crt(u,q,v,ss) for u in us for v in residues(S,b)]
        for a in range(269-ia):
            pp=P**a;g=pp*ss;period=sb*pp
            lb=max(rough,isqrt(q*g//2),P**max(0,a-2),S**max(0,b-2))
            if lb>maxt:continue
            bits=num.bit_length()-den.bit_length()+1+78*g.bit_length()
            if bits<0:continue
            ub=min(maxt,1<<((bits+79)//80))
            if lb>ub:continue
            ii=invbase(q,b,pp)
            for u in ls:
                for v in residues(P,a):
                    r0=combine(u,sb,v,pp,ii);lo=max(0,-((r0-lb)//period));hi=(ub-r0)//period
                    if hi-lo>100:return True,('uncovered',a,b,hi-lo)
                    for k in range(lo,hi+1):
                        r=r0+period*k
                        if r<=1 or r%2==0 or gcd(r,7*11*19*P*S*q*D)>1 or r**80*den>num*g**78 or pow(2,r-1,r)!=1:continue
                        z=r*r+r+1
                        if any(z%t==0 for t in (7,11,19)) or valuation(z,P)!=a or valuation(z,S)!=b or z%(q*q)==0:continue
                        return True,('candidate',a,b,r)
    return False,None
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('i',type=int);p.add_argument('j',type=int);p.add_argument('k',type=int);args=p.parse_args();m=P**args.i*S**args.j;q=2*m*args.k-1;print(possible(q,m),flush=True)
