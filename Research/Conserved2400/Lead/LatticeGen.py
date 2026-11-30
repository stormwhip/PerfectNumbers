"""Optional FLINT finder; centered polynomial, size-reduce the diagonal basis first."""
from math import comb,log2,ceil
from functools import cache
from flint import fmpz_mat
from Powers import params,trim,noint

@cache
def pows(n,l):return n**l

def find(D,c,M,r,lo,hi):
    L,U,mid,K=params(D,M,r,lo,hi)
    if K<=0:assert L>U or D%L**c;return None
    a=mid*pow(M,-1,D)%D;a=min((a,a-D),key=abs);opts=[]
    for n in range(max(c+1,4),52):
        for k in range(1,(n-1)//c+2):
            margin=c*k*log2(L)-(n-1)/2*log2(K)-sum(max(0,k-i//c) for i in range(n))*log2(D)/n
            if margin>n*.22+2:opts.append((n,-margin,k))
    for n,_,k in sorted(opts)[:3]:
        # A genuine divisor b^c|D and b|(x+a). Thus after translating y=x+a,
        # each coefficient of y^j must contain D^max(0,k-floor(j/c)).
        # Choose short monic polynomials in x basis by modular back-substitution.
        ds=[pows(D,max(0,k-j//c)) for j in range(n)]; V=[]
        for j,d in enumerate(ds):
            v=[0]*n;v[j]=d
            # In f(y-a), coefficient at y^i is v[i]+sum_{m>i} v[m] C(m,i)(-a)^(m-i).
            for i in range(j-1,-1,-1):
                g=ds[i]
                if g>1:
                    val=(-sum(v[m]*comb(m,i)*pow(-a,m-i,g) for m in range(i+1,j+1)))%g
                    v[i]=min((val,val-g),key=abs)
            V.append([v[i]*K**i for i in range(n)])
        z=fmpz_mat(V).lll(delta=.85);fs=[]
        for v in z.tolist():
            if sum(map(abs,v))>=L**(c*k):continue
            f=trim([int(x)//K**i for i,x in enumerate(v)])
            for g in fs:
                if noint(f,g,K):return [k,[f,g]]
            fs.append(f)
    raise ValueError(('unproved window',L.bit_length(),K.bit_length()))
