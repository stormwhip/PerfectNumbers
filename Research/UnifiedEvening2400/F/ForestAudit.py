"""Independent prefix forest audit: standalone scalar Euler-budget recursion + affine ECPP.
Check all five old terminals in the packet; never trust cached floor or discovery factors.
"""
from pathlib import Path
from math import prod,gcd,isqrt
from functools import cache
from hashlib import sha256
import json,gzip,sys
assert __debug__
BASE=Path(__file__).resolve().parents[2];B=10**2400; BP=BASE/'UnifiedEvening2400'/'B'
raw=(BASE/'AstraFinalAfternoon2400/Overnight19222/Overnight19222.json.gz').read_bytes();assert sha256(raw).hexdigest()=='11caf3a22e894ddd669cd454fa8b1f3aa0e864894bd48ba17dd2760e49dd831b';pack=json.loads(gzip.decompress(raw));T=7579985624053;R=3705121363;U=3789992812027;V=108501737266216818637411
ps=[[(19,222),(T,f),(R,g),(U if f==1 else V,h)] for f,g,h in [(1,22,2),(1,22,16),(18,2,10),(18,22,6),(18,22,10)]]
extra=[[2185310438950268819209],[],[629311,12328051,371183958661],[1254751],[]];primes={}; used=set()

def ec(n,t,s,a,P):
    m=n+1-t;assert n>3 and gcd(n,6)==1 and t*t<4*n and s>=1 and m%s==0
    q=m//s;assert q<n and q>(isqrt(isqrt(n))+2)**2
    x,y=P;b=(y*y-x*x*x-a*x)%n;assert gcd(4*a**3+27*b*b,n)==1
    def add(A,C):
        if A is None:return C
        if C is None:return A
        x,y=A;u,v=C
        if x==u:
            if (y+v)%n==0:return None
            assert y==v;d=2*y;k=3*x*x+a
        else:d=u-x;k=v-y
        k=k*pow(d,-1,n)%n;z=(k*k-x-u)%n
        return z,(k*(x-z)-y)%n
    def mul(k,A):
        W=None
        while k:
            if k%2:W=add(W,A)
            k//=2
            if k:A=add(A,A)
        return W
    W=mul(s,(x%n,y%n));assert W is not None and mul(q,W) is None
    return q

@cache
def prime(n):
    if n>=2**64:
        used.add(n);v=n
        while v>=2**64:
            for row in primes[str(v)]:
                assert row[0]==v;v=ec(*row)
        return prime(v)
    if n<3:return n==2
    if not n%2:return False
    d=n-1;s=0
    while not d%2:d//=2;s+=1
    return all(not a%n or pow(a,d,n)==1 or any(pow(a,d*(1<<k),n)==n-1 for k in range(s)) for a in (2,325,9375,28178,450775,9780504,1795265022))

def sigma(x,h):return (x**(h+1)-1)//(x-1)
def strip(x,s):
    while (d:=gcd(x,s))>1:x//=d
    return x

def val(x,p):
    e=0
    while x%p==0:x//=p;e+=1
    return e

def replay(row):
    P=ps[row-1];tr=pack['branches'][row-1];assert P==list(map(tuple,tr['prefix']));suffix=str(row) if row<5 else ''
    dx=json.loads((BP/f'NineteenEdges{suffix}.json').read_bytes());assert set(dx)=={'0'};dx=dx['0']; head=dx['head'];assert head>=1
    primes.update(pack['ecpp']);primes.update(json.loads((BP/f'NineteenChains{suffix}.json').read_bytes()))
    X=prod(q**h for q,h in P);S=prod(sigma(q,h) for q,h in P);locked=sum(h%2 for q,h in P);assert locked<=1 and all(not h%2 or h%4==q%4==1 for q,h in P)
    assert (S%2==1 if not locked else S%4==2)
    D=strip(S//(2 if locked else 1),X);assert X*D<=B
    old=tr['owners']+dx['add'];own=dict(old);assert len(own)==len(old)
    nodes=set(tr['roots'])|set(extra[row-1])|set(own);assert not nodes.intersection(dict(P));assert all(q in nodes for q in own.values())
    roots=set(q for q in nodes if D%q==0);own={q:z for q,z in own.items() if q not in roots}
    return lower(P,roots,own,head,row)

def lower(P,roots,own,head,row,ban=()):
    X=prod(q**h for q,h in P);S=prod(sigma(q,h) for q,h in P);locked=sum(h%2 for q,h in P);assert locked<=1 and all(not h%2 or h%4==q%4==1 for q,h in P);assert head>0 and (S%2==1 if not locked else S%4==2)
    D=strip(S//(1+locked),X);assert X*D<=B and gcd(D,X)==1
    nodes=set(roots)|set(own);assert not set(roots)&own.keys() and not nodes.intersection(dict(P))
    assert all(D%q==0 for q in roots) and all(D%q and z in nodes for q,z in own.items());assert all(val(S,p)<=h for p,h in P)
    # Construct unique valid descendants from each root, with no search-witness weights.
    children={q:[] for q in nodes}
    for q,z in own.items():children[z].append(q)
    seen=set();queue=list(roots)
    while queue:
        p=queue.pop();assert p not in seen;seen.add(p);queue.extend(children[p])
    assert seen==nodes
    assert all(prime(p) for p in nodes|set(dict(P)))
    banprod=prod(ban);assert not set(ban)&nodes and gcd(banprod,X*S)==1
    mask=prod(nodes)*X*D
    # Budget e=0 or 1 permits at most one special component in the subtree.
    @cache
    def dp(p,k,e):
        best=B+1
        for special in range(1+int(e and p%4==1)):
            h=k+((1-k)%4 if special else k%2);step=4 if special else 2
            if special and gcd(p+1,banprod)!=1:continue
            j=0
            while j<head:
                size=p**h
                if size>=best:break
                out=sigma(p,h)//(1+special)
                if gcd(out,banprod)>1:h+=step;continue
                j+=1;live=[(c,val(out,c)) for c in children[p] if out%c==0]
                base=size*strip(out,mask); comps=[dp(c,a,0) for c,a in live];cost=base*prod(comps)
                if e and not special:
                    for (c,a),v in zip(live,comps):best=min(best,cost//v*dp(c,a,1))
                best=min(best,cost);h+=step
            best=min(best,p**h)
        return best
    hs={q:val(D,q) for q in roots};mass=X*D//prod(q**h for q,h in hs.items());vs={q:dp(q,h,0) for q,h in hs.items()};z=mass*prod(vs.values());z=min([z]+([] if locked else [z//vs[q]*dp(q,h,1) for q,h in hs.items()]))
    f=len(str(z))-1;print('row',row,'roots/edges',len(roots),len(own),'Euler locked',locked,'floor',f,'ECPP primes total',len(used),flush=True);return z>B
if __name__=='__main__':
    rows=list(map(int,sys.argv[1:])) or [1,2,3,4,5];assert all(replay(row) for row in rows)
