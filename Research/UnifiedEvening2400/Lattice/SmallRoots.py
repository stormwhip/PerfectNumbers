"""Unknown divisor in a residue class. FLINT discovery only; portable polynomial witnesses."""
from math import gcd,comb,isqrt
from pathlib import Path
import json,gzip,sys
from functools import lru_cache
BASE=Path(__file__).resolve().parent
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)

def trim(f):
    while f and not f[-1]:f.pop()
    return f

def cop(f,g,p=65537):
    f=trim([v%p for v in f]);g=trim([v%p for v in g]);
    while g:
        while len(f)>=len(g):
            a=f[-1]*pow(g[-1],-1,p)%p; j=len(f)-len(g)
            for i,b in enumerate(g):f[i+j]=(f[i+j]-a*b)%p
            trim(f)
        f,g=g,f
    return len(f)==1

def noint(f,g,K):
    if (f[-1]%65537 or g[-1]%65537) and cop(f,g):return True
    for p in (2,3,5,7,11,13,47,53,103,269):
        def roots(h):
            c=gcd(*h);q=[z//c%p for z in h];out=set()
            for x in range(p):
                v=0
                for a in reversed(q):v=(v*x+a)%p
                if v==0:out.add(x)
            return out
        if not roots(f).intersection(roots(g)):return True
    f=list(f);g=list(g)
    while len(g)>1:
        while len(f)>=len(g):
            a,b=f[-1],g[-1];j=len(f)-len(g);c=gcd(a,b);a//=c;b//=c
            f=[x*b for x in f]
            for i,v in enumerate(g):f[i+j]-=a*v
            trim(f);content=gcd(*f) if f else 0
            if content>1:f=[x//content for x in f]
        if not f:break
        f,g=g,f
    if len(g)==1:return True
    return len(g)==2 and (g[0]%g[1]!=0 or abs(g[0]//g[1])>K)

def params(N,M,r,lo,hi):
    start=lo+(r-lo)%M;end=hi-(hi-r)%M
    mid=start+M*((end-start)//(2*M));K=(end-mid)//M
    return start,end,mid,K

def rows(N,a,K,k,n):
    for j in range(n):
        b=min(j,k);v=[0]*n
        for i in range(b+1):
            h=j-b+i;v[h]=comb(b,i)*a**(b-i)*N**(k-b)*K**h
        yield v

def poly(a,b,sign=1):
    return [sum(a[j]*comb(j,i)*(sign*b)**(j-i) for j in range(i,len(a))) for i in range(len(a))]

def verify(N,M,r,lo,hi,w):
    L,U,mid,K=params(N,M,r,lo,hi)
    if K<=0:
        assert w is None and (L>U or N%L);return
    a=mid*pow(M,-1,N)%N;k,fs=w
    assert k>=1 and len(fs)==2
    for f in fs:
        assert f and f[-1] and sum(abs(v)*K**i for i,v in enumerate(f))<L**k
        assert all(not (v%N**max(0,k-i)) for i,v in enumerate(poly(f,a,-1)))
    assert noint(*fs,K)

def discover(N,M,r,lo,hi):
    from flint import fmpz_mat
    L,U,mid,K=params(N,M,r,lo,hi)
    if K<=0:
        assert L>U or N%L;return None
    a=mid*pow(M,-1,N)%N;a=min((a,a-N),key=abs)
    opts=[]
    for n in range(3,18):
        for k in range(1,n):
            # determinant of weighted triangular basis
            from math import log2
            margin=k*log2(L)-(k*(k+1)*log2(N)/n+(n-1)*log2(K))/2
            if margin>0:opts.append((n,-margin,k))
    for n,_,k in sorted(opts):
        z=fmpz_mat(list(rows(N,a,K,k,n))).lll();fs=[]
        for v in z.tolist():
            v=list(map(int,v));
            if sum(map(abs,v))>=L**k:continue
            f=trim([t//K**i for i,t in enumerate(v)])
            for g in fs:
                if noint(f,g,K):return [k,[f,g]]
            fs.append(f)
    raise ValueError(('not found',lo.bit_length(),hi.bit_length()))

def table(N,M,r,book=None):
    assert gcd(N,M)==gcd(r,M)==1
    top=isqrt(N);out=[]
    for rr in (r,N*pow(r,-1,M)%M):
        lo=rr
        while lo<=top:
            if book is None:
                hi=min(top,lo<<48)
                while True:
                    try:w=discover(N,M,rr,lo,hi);break
                    except ValueError:
                        if hi<=lo:raise
                        hi=isqrt(lo*hi)
            else:hi,w=book[len(out)]
            assert lo<=hi<=top;verify(N,M,rr,lo,hi,w);out.append([hi,w]);lo=hi+1+(rr-hi-1)%M
    if book is not None: assert len(out)==len(book)
    return out

def run():
    N=(3229**103-1)//3228;A=(31**269-1)//30//3229
    disc=sys.argv[1:2]==['--discover']; tasks=[(int(x.split(':')[0]),int(x.split(':')[1]),int(x.split(':')[2])) for x in sys.argv[(2 if disc else 1):]]
    for ell,i,j in tasks:
        Z=N if ell==103 else A;assert ell in (103,269)
        M0=31**i*3229**j;M=4*ell*M0;r=1+4*ell*((-2*pow(4*ell,-1,M0))%M0)
        path=BASE/f'P{ell}_{i}_{j}.json.gz'
        def load():return json.loads(gzip.decompress(path.read_bytes()))
        b=table(Z,M,r,None if disc else load());
        if disc:path.write_bytes(gzip.compress(json.dumps(b,separators=(',',':')).encode(),mtime=0))
        print(ell,i,j,len(b),max((len(f) for _,w in b if w for f in w[1]),default=0),flush=True)
if __name__=='__main__':
    assert __debug__;run()
