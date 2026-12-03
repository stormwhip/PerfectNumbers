"""Audit exact product-derived affine congruences for h174's hard intervals."""
from math import gcd
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent


def affine(n,m,r,a,b):
    # If q=r+m*x divides n, its complement must be c=s+m*y.
    assert gcd(r,m)==gcd(n,m)==1
    s=n*pow(r,-1,m)%m
    lo=(n+r+m*b-1)//(r+m*b)
    hi=n//(r+m*a)
    c=(lo-s+m-1)//m; d=(hi-s)//m
    T,rem=divmod(n-r*s,m)
    assert rem==0
    # In addition to exact bounds, s*x+r*y=T (mod m).
    A=-s*pow(r,-1,m)%m; B=T*pow(r,-1,m)%m
    return c,d,A,B


def fs(n,m,a,b):
    """Sum floor((a*i+b)/m) for 0<=i<n, Euclidean, integer only."""
    z=0
    while True:
        q,a=divmod(a,m);z+=q*n*(n-1)//2
        q,b=divmod(b,m);z+=q*n
        top=a*n+b
        if top<m:return z
        n,b=divmod(top,m); a,m=m,a


def rectangle(n,m,r,a,b):
    c,d,A,B=affine(n,m,r,a,b)
    if d<c:return 0
    length=b-a+1;shift=A*a+B
    return fs(length,m,A,shift-c)-fs(length,m,A,shift-d-1)


def selftest():
    for n in range(9):
        for m in range(1,10):
            for a in range(-9,10):
                for b in range(-9,10):
                    assert fs(n,m,a,b)==sum((a*i+b)//m for i in range(n))
    for n,m,r,a,b in ((371,5,1,1,7),(219,7,3,1,4),(9827,11,4,1,27)):
        c,d,A,B=affine(n,m,r,a,b)
        assert rectangle(n,m,r,a,b)==sum((y-A*x-B)%m==0 for x in range(a,b+1) for y in range(c,d+1))


def main():
    selftest()
    g=json.loads((HERE.parent/'NeighborScreen'/'Open174.json').read_bytes())['phi11']
    rows=[]
    for i in range(9,40):
        n,m,r,a,b=g[i]; c,d,_,_=affine(n,m,r,a,b); x=rectangle(n,m,r,a,b)
        rows.append(x)
        print(i,'modulus bits',m.bit_length(),'X bits',(b-a+1).bit_length(),
              'Y bits',(d-c+1).bit_length(),'affine pair count bits',x.bit_length())
    print('Exact affine rectangles:',len(rows),'empty',rows.count(0),
          'pair sum bits',sum(rows).bit_length(),'min/max pair-count bits',min(rows).bit_length(),max(rows).bit_length())


if __name__=='__main__':main()
