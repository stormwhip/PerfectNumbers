"""Independent support-colour price. Hensel-lift by derivative, not Teichmueller power.
Explicitly allow pseudoprimes as extra costs; lack of a witness is never primality.
"""
from math import prod
from fractions import Fraction as F
from functools import cache
import sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[2]; B=10**2400
@cache
def may(p):return p>=3 and p%2 and not any(p!=t and p%t==0 for t in range(3,100,2)) and pow(2,p-1,p)==1

def losses(es):
    rem={};roots=[2,4];m=7;z={}
    for j in range(1,max(es)+1):
        for p in roots:
            assert (p*p+p+1)%m==0
            if p%3==2 and may(p):rem[p]=F(m,p)
        if j in es:z[j]=prod(rem.values(),start=F(1))
        roots=[p+m*(-((p*p+p+1)//m)*pow(2*p+1,-1,7)%7) for p in roots];m*=7
    return z

@cache
def ordone(k,w):
    a=k-w;c=2*k+w;v=F(1);p=43
    if 1048576**(6*a)<7**c:return None # same resource horizon as frozen list
    while p**(6*a)<7**c:
        if may(p):
            j=1;best=F(1)
            while True:
                f=F(7**(c*j),p**(a*(7**j-1)))
                if f<=1:break
                best=max(best,f);j+=1
            v*=best
        p+=42
    return v

def main():
    es=json.loads((R/'JointFrontier2400/OpenFrontier.json').read_bytes())['ByRoot']['7']['Keys'];ls=losses(es)
    for e in es:
        last=-1;arg=None
        for k in [1,*range(4,17)]:
            w=k-1;a=k-w;c=2*k+w;v=ordone(k,w)
            if v is None:continue
            d=v*ls[e]**(2*(k+w));assert 5**(18*k)>7**c and 29**(6*k)>7**c
            def close(s):return 7**(e*k+(e-s)*c)*max(5,2*7**s-1)**a*d.denominator>B**k*d.numerator
            # Q(s+1)/Q(s) <= 8, whereas 7^c > 8^a, including the step from zero.
            assert 7**c>8**a
            l=-1;h=e+1
            while h-l>1:
                m=(l+h)//2
                if close(m):l=m
                else:h=m
            if l>last:last=l;arg=(k,w)
        print(e,last,arg,flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    main()
