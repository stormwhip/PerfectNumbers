"""Independent exact replay of (7,906) fifth-Euler candidate branching trees.
Imports only stdlib. Unknown Euler location selected afresh at every bound.
"""
from math import gcd,prod
from functools import cache
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys,json

H=Path(__file__).resolve().parent.parent/'A';A=(7**907-1)//6
@cache
def certs():return json.loads((H/'prime.json').read_bytes())
@cache
def eccerts():return json.loads((H/'ec.json').read_bytes())
@cache
def prime(n):
    if n==2:return True
    if n>=2**64 and str(n) not in certs():
        old=Path(__file__).resolve().parents[2]/'RootFiveNext';sys.path.insert(0,str(old));from PrimeCheck import level
        ec=eccerts();k=n
        for st in ec[str(n)]:assert st[0]==k;k=level(*st)
        return k<n and prime(k)
    if n>=2**64:
        fs={int(q):e for q,e in certs()[str(n)].items()};a=prod(q**e for q,e in fs.items());assert n%2 and all(1<q<n and e>0 and prime(q) for q,e in fs.items()) and (n-1)%a==0 and a*a>n
        return all(any(pow(g,n-1,n)==1 and gcd(pow(g,(n-1)//q,n)-1,n)==1 for g in range(2,2000)) for q in fs)
    assert 2<n and n%2
    d=n-1;r=0
    while d%2==0:r+=1;d//=2
    for a in [2,325,9375,28178,450775,9780504,1795265022]:
        if a%n==0:continue
        x=pow(a,d,n)
        if x==1 or any(pow(x,1<<i,n)==n-1 for i in range(r)):continue
        return False
    return True
@cache
def sig(p,h):return (p**(h+1)-1)//(p-1)
@cache
def factor(p,h):
    n=sig(p,h);m=1
    while n%7==0:n//=7;m*=49
    return F(p**h,m)

def check(mode):
    inside=mode=='in'; lim=10**(34 if inside else 55); hist=Counter(); tree=json.loads((H/(mode+'.json')).read_bytes())
    def visit(nd,fixed,free):
        assert not set(fixed)&free
        placed=inside or 5 in fixed.values();cost=prod(factor(p,h) for p,h in fixed.items())
        def minprice(ordinary):
            roots=prod(factor(p,2) for p in free)
            options=[roots]
            if not placed:
                options += [roots/factor(p,2)*factor(p,5) for p in free-{ordinary} if p%4==1]
            return cost*min(options)
        ab=F(sig(7,906),7**906)*prod(F(sig(p,h),p**h) for p,h in fixed.items())*prod(F(sig(p,2),p**2) for p in free)
        if nd is True:
            assert 19 in free|set(fixed) or ab>2 or minprice(None)>lim
            hist['finite_leaves']+=1;return
        assert isinstance(nd,dict);p,h=nd['p'],nd['stop'];assert p in free and h%2==0 and h>=2
        # For all even h'>=h, cost ratio vs square >= p^(h'-2)/(h'+1)^2 by LTE.
        assert p**(h-2)*minprice(p)>lim*(h+1)**2; assert p*(h+1)>h+3
        exps=set(range(2,h,2))|({5} if not placed and p%4==1 else set());assert set(map(int,nd['row']))==exps;hist['nodes_tails']+=1
        for j in exps:
            ds,sub=nd['row'][str(j)];assert len(ds)==len(set(ds));assert all(t!=7 and A%t and prime(t) and sig(p,j)%t==0 for t in ds)
            visit(sub,{**fixed,p:j},(free|set(ds))-set(fixed)-{p})
    # 3 forced by 6|length of fifth Euler, q!=3. 3 not a divisor of A.
    assert A%3 and 579125*10**2400 < 7**2718*10**111
    visit(tree,{}, {3});print(mode, dict(hist))
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    for s in sys.argv[1:] or ['in','out']:check(s)
