"""Independent accounting of A's next-smallest-prime alternatives at q=13,97."""
import json
from functools import cache
from fractions import Fraction as F
from math import prod,isqrt
from collections import Counter
from FifthCheck import factor,H,A,prime,sig
from LinearCheck import check
@cache
def light():
    m=7;roots=[2,4];small=set();big=0
    for _ in range(906):
        for r in roots:
            for x in range(r,10*m+1,m):
                if x%2 and x not in (7,19):
                    if x<=10**9:small.add(x)
                    else:big+=1
        roots=[r+m*(-((r*r+r+1)//m)*pow(2*r+1,-1,7)%7) for r in roots];m*=7
    return small,big
@cache
def reciprocal(L):
    small,big=light();assert (10**7)**110>A
    return sum((F(1,x-1) for x in small if x>L),F(big,10**9)+F(109,10**7))

def run(q):
    tree=json.loads((H/f'small{q}.json').read_bytes());initial={3:2,13:1} if q==13 else {3:2,13:2,61:2,97:1};cnt=Counter();B=10**55
    def walk(node,rows,free,lo):
        c=prod(factor(p,h) for p,h in rows.items())*prod(factor(p,2) for p in free);y=prod(sig(p,h) for p,h in rows.items());x=prod(p**h for p,h in rows.items());ab=F(sig(7,906)*y,7**906*x)*prod(F(sig(p,2),p*p) for p in free)
        if node is True:
            assert c>B or 19 in set(rows)|free or ab>2 or any(y%(p**(h+1))==0 for p,h in rows.items());cnt['leaves']+=1;return
        if 'next' in node:
            assert not free;L=node['L'];assert 50<=L and lo<=L<10**6; k=0
            while c*100**(k+1)<=B:k+=1
            assert reciprocal(L)+F(k,L)<1-ab/2
            ps={p for p in range(lo+1,L+1) if p%2 and p not in {7,19} and p not in rows and prime(p)};assert ps==set(map(int,node['next']));cnt['smallest']+=1
            for p in ps:walk(node['next'][str(p)],rows,{p},p)
        else:
            p,h=node['p'],node['stop'];assert p in free and h>=2 and h%2==0 and c*p**(h-2)>B*(h+1)**2 and p*(h+1)>h+3;cnt['tails']+=1;assert set(range(2,h,2))==set(map(int,node['row']))
            for j in range(2,h,2):
                fac,child=node['row'][str(j)];assert all(prime(t) and t!=7 and A%t and sig(p,j)%t==0 for t in fac)
                walk(child,{**rows,p:j},(free|set(fac))-set(rows)-{p},lo)
    walk(tree,initial,set(),2);print(q,cnt)
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    for q in [13,97]:run(q)
