from collections import defaultdict
from functools import cache
from math import gcd,prod
B=10**2400

def replay(s,k,o):
    # Independent exhaustive search with raw-power tails instead of Compose's
    # head cap. State pair = no Euler in this subtree / at most one anywhere.
    U=prod(s.rows)*prod(k)*prod(q for q,p in o)*s.D
    def strip(n):
        while (g:=gcd(n,U))!=1:n//=g
        return n
    def val(n,q):
        count=0
        while n%q==0:n//=q;count+=1
        return count
    kids=defaultdict(list)
    for q,p in o:kids[p].append(q)
    def join(x,y):
        a,b=x;c,d=y
        return min(B+1,a*c),min(B+1,a*d,b*c)
    @cache
    def cell(p,need):
        a=b=B+1
        for start,step in ((0,2),(1,4)):
            if start and p%4!=1:continue
            j=need+(start-need)%step
            while (w:=p**j)<(b if start else a):
                sigma=(p*w-1)//(p-1)
                if gcd(sigma,prod(s.bad))==1:
                    odd=sigma//(2 if start else 1);n=w*strip(odd);v=(B+1 if start else n,n)
                    for c in kids[p]:
                        if (e:=val(odd,c)):v=join(v,cell(c,e))
                    a=min(a,v[0]);b=min(b,v[1])
                j+=step
        return a,b
    d=s.D
    for p in k:d//=p**val(d,p)
    v=(s.X*d,)*2
    for p in k:v=join(v,cell(p,max(1,val(s.D,p))))
    return v[1]
