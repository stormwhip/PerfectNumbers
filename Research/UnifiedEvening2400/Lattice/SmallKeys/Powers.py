"""Deterministic unknown prime-power divisor restricted intervals, independent witness acceptance."""
import sys
from pathlib import Path
from math import comb,gcd,log2
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent));from SmallRoots import params,trim,noint,poly

def verify(D,c,M,r,lo,hi,w):
    L,U,mid,K=params(D,M,r,lo,hi)
    if K<=0:
        assert w is None and (L>U or D%L**c);return
    a=mid*pow(M,-1,D)%D;k,fs=w;assert k>=1 and len(fs)==2
    for f in fs:
        assert f and f[-1] and sum(abs(v)*K**i for i,v in enumerate(f))<L**(c*k)
        assert all(not (v%D**max(0,k-i//c)) for i,v in enumerate(poly(f,a,-1)))
    assert noint(*fs,K)

def find(D,c,M,r,lo,hi):
    from flint import fmpz_mat
    L,U,mid,K=params(D,M,r,lo,hi)
    if K<=0:assert L>U or D%L**c;return None
    a=mid*pow(M,-1,D)%D;a=min((a,a-D),key=abs);opts=[]
    for n in range(3,20):
        for k in range(1,(n-1)//c+2):
            margin=c*k*log2(L)-((n-1)/2*log2(K)+sum(max(0,k-j//c) for j in range(n))*log2(D)/n)
            if margin>0:opts.append((n,-margin,k))
    for n,_,k in sorted(opts):
        V=[]
        for j in range(n):
            b=min(j,c*k);v=[0]*n
            for i in range(b+1):
                ix=j-b+i;v[ix]=comb(b,i)*a**(b-i)*D**(k-b//c)*K**ix
            V.append(v)
        fs=[]
        for v in fmpz_mat(V).lll().tolist():
            if sum(map(abs,v))>=L**(c*k):continue
            f=trim([int(x)//K**i for i,x in enumerate(v)])
            for g in fs:
                if noint(f,g,K):return [k,[f,g]]
            fs.append(f)
    raise ValueError
