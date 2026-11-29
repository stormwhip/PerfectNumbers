"""Python >=3.8, standard library only. Run without -O."""
from math import gcd,isqrt,prod
import json
T=(19,7579985624053,3705121363,108501737266216818637411)
u=3789992812027
rows=[(1,22,u,2),(1,22,u,16),(18,2,T[-1],10),(18,22,T[-1],6),(18,22,T[-1],10)]
def S(x,h): return (x**(h+1)-1)//(x-1)
def val(z,p):
    a=0
    while z%p==0: a+=1;z//=p
    return a
def pure(tar,cap):
    # An odd x yields F(x)=P == 3 or 7 mod 8; use stronger subsuming exact filters.
    mods=[64,63,65,11,17,23,29,31]
    allow=[{(x*x+x+1)%m for x in range(m) if m!=64 or x%2} for m in mods]
    grids=[[q**a for a in range(k+1)] for q,k in zip(tar,cap)];hits=[]
    for b,pb in enumerate(grids[1]):
     for c,pc in enumerate(grids[2]):
      for d,pd in enumerate(grids[3]):
       for e in range(2):
        P=pb*pc*pd*3**e
        for a in range(cap[0]+1):
         if all(P%m in r for m,r in zip(mods,allow)):
          y=isqrt(4*P-3);x=(y-1)//2
          if x>1 and x%2 and x*x+x+1==P: hits.append([x,e,a,b,c,d])
         P*=19
    return hits
def row(f,g,w,j):
    tar=(*T[:3],w);h=(222,f,g,j);X=prod(p**k for p,k in zip(tar,h));s=prod(S(p,k) for p,k in zip(tar,h));s//=2**val(s,2);L=X*(s//gcd(s,X));D=L//X;cap=[k-val(s,p) for k,p in zip(h,tar)]
    return tar,h,X,L,D,cap
def extra223():
    tar,h,X,L,D,cap=row(*rows[-1]);M=10**2400;K=T[1]**17*T[2]**21
    # Bound x for internal sources without prime-progressions, using x^c <= D.
    # x^222 < M K/L directly from the actual output >x^222; first elementary bound.
    N=1
    while L*N**222<M*K:N*=2
    from math import isqrt
    sieve=bytearray(b'\1')*N;sieve[:2]=b'\0\0'
    for p in range(2,isqrt(N-1)+1):
        if sieve[p]:sieve[p*p::p]=b'\0'*len(sieve[p*p::p])
    hits=[];supply=[]
    for p in range(3,N,2):
        if not sieve[p] or p in tar:continue
        c=val(D,p)
        if c>222 or L*p**(444-c)>=M*K:continue
        H=S(p,222);aa=[val(H,q) for q in tar];fee=L*p**(222-c)*(H//prod(q**a for q,a in zip(tar,aa)))
        if any(aa):supply.append([p,aa]);
        if fee<=M and all(a<=k for a,k in zip(aa,cap)):hits.append([p,c,aa,len(str(fee))-1])
    return {'integer_ceiling_exclusive':N,'size_survivors':hits,'any_hit_after_prefilter':supply}
if __name__=='__main__':
    result={}
    for rr in rows:
        *_,cap=row(*rr);res=pure((*T[:3],rr[2]),cap);result[str(rr)]={'cap':cap,'all_odd_pure_integer_solutions':res}
    result['extra223']=extra223();print(json.dumps(result,indent=2))
