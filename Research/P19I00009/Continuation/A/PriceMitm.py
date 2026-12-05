"""Bound exact low-height CRT discount census by meet-in-the-middle."""
from bisect import bisect_left,bisect_right
from itertools import product
from math import gcd,prod
from PriceSpeed import small_rows as fallback


def small_rows(T,targets,gaps,e,cap,allow=None,max_half=350_000):
    assert e>=2 and len(targets)==len(gaps)==len(set(targets)) and all(q>2 for q in targets)
    hi=T.root(cap,e)
    if hi<3:return set()
    levels=[]
    for q,g in zip(targets,gaps):
        ds=[d for d in range(2,e+2) if (e+1)%d==0 and (q-1)%d==0]
        lv=[(1,(0,))]
        for j in range(1,g+1):
            R=tuple(r for d in ds for r in T.lift(q,d,j) if r<=hi)
            if not R:break
            lv.append((q**j,R))
        levels.append(lv)
    # Optimize per chosen return vector (each modulus has one CRT coefficient
    # per component). A strict discount imposes r < M and no omitted lift.
    hits=set();seen=set();ps=tuple(T.O.primes(1000));wheel=prod(ps);sp=set(ps)
    for vec in product(*levels):
        cols=[(p,r) for p,r in vec if p!=1]
        if not cols:continue
        M=prod(p for p,_ in cols)
        limit=min(hi,T.root(M*M-1,e))
        if limit<3:continue
        z=[[],[]];cost=[1,1]
        for p,rs in sorted(cols,key=lambda t:-len(t[1])):
            i=int(cost[0]>cost[1]);F=(M//p)*pow(M//p,-1,p)
            z[i].append(tuple(F*r%M for r in rs if r<=limit));cost[i]*=len(z[i][-1])
        if not all(cost):continue
        if max(cost)>max_half:return fallback(T,targets,gaps,e,cap,allow)
        R=sorted(sum(v)%M for v in product(*z[1]));L=(sum(v)%M for v in product(*z[0]))
        for a in L:
            l=(3-a)%M;u=l+limit-3
            intervals=((l,u),) if u<M else ((l,M-1),(0,u-M))
            for l0,h0 in intervals:
                x=bisect_left(R,l0);y=bisect_right(R,h0)
                for b in R[x:y]:
                    r=(a+b)%M
                    if r in seen or not r%2:continue
                    seen.add(r)
                    if (gcd(r,wheel)==1 or r in sp) and (allow is None or allow(r,e)) and T.fermat(r):hits.add(r)
    return hits
