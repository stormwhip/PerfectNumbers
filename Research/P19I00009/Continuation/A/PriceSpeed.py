"""Exact accelerated discount census; fast CRT inverse cache and small-prime witnesses."""
from functools import cache
from math import gcd,prod


@cache
def inverse(m,n):return pow(m,-1,n)


def small_rows(T,targets,gaps,e,cap,allow=None):
    hi=T.root(cap,e)
    if hi<3:return set()
    opts=[]
    for p,g in zip(targets,gaps):
        orders=[d for d in range(2,e+2) if (e+1)%d==0 and (p-1)%d==0]
        levels=[(1,(0,))]
        for j in range(1,g+1):
            rs=tuple(r for d in orders for r in T.lift(p,d,j) if r<=hi)
            if not rs:break
            levels.append((p**j,rs))
        opts.append(levels)
    opts.sort(key=lambda levels:sum(len(rs) for _,rs in levels))
    hits=set(); seen=set()
    # For a strictly discounted low row r^e < M^2, e>=2 gives r<M.
    # Thus r is exactly the canonical representative for its true return
    # vector. We need no scan of repeated representatives per CRT class.
    wheel=prod(T.O.primes(1000)); small=set(T.O.primes(1000))
    def go(i,x,m):
        if i==len(opts):
            if x in seen or x<3 or not x%2 or x**e>=m*m:return
            seen.add(x)
            if (gcd(x,wheel)==1 or x in small) and (allow is None or allow(x,e)) and T.fermat(x):hits.add(x)
            return
        go(i+1,x,m)
        for n,rs in opts[i][1:]:
            inv=inverse(m,n); k=m*n
            for y in rs:
                z=x+m*((y-x)*inv%n)
                if z<=hi:go(i+1,z,k)
    go(0,0,1)
    return hits
