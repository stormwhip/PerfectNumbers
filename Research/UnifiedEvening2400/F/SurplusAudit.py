"""Check all claimed 3^856 surplus depths and every one-parent refund using integer-only independent tariff aggregation."""
from pathlib import Path
from math import prod,gcd,isqrt
from itertools import accumulate
from collections import Counter
B=10**2400;X=3**856;W=3*X;A=(W-1)//2;assert isqrt(A)**2!=A;R=2056800000002;L=15000;K=L*L;ban=(7,11,13,19,31);H=prod(ban);assert __debug__
P=[p for p in range(2,L+1) if all(p%d for d in range(2,isqrt(p)+1))]; used=set();tar=[];refund=[]
for p in P:
    if p%3!=1 or p in ban:continue
    l=p*p+p+1
    if gcd(l,H)!=1:continue
    n=l//3;fs=set()
    for t in P:
        if t*t>n:break
        if not n%t:fs.add(t)
        while n%t==0:n//=t
    if n>1:fs.add(n)
    bonus=1;items=[]
    for t in fs-used:
        assert l%t==0 and all(t%j for j in range(2,isqrt(t)+1))
        if t>=100097600002 or t%3!=1:continue
        weight=t**4 if gcd(t*t+t+1,H)>1 else t*t//K if t>L else 0
        if weight>1:items.append((weight,t))
    for a,t in sorted(items,reverse=True):
        if p*p*bonus>=K:break
        assert A%t;used.add(t);bonus*=a
    unit=min(K,p*p*bonus);tar.append(unit)
    if unit>p*p:refund.append((unit,p*p))
    v=3
    while p**(2*v)<K and gcd((p**(3*v)-1)//(p-1),H)==1:
        tar.append(p**(2*v));v*=3

def costs(tar):return [1,*accumulate(sorted(tar+[K]*176)[:176],int.__mul__)]
M=costs(tar);O=M.copy()
for a,p2 in refund:
    v=tar[:];v.remove(a);v.append(p2);O=list(map(min,O,costs(v)))

def inner(s,m):
    k=856-s;y=3**s;q=2*m*y-1;den=max(q,W)*(W//y+4)
    return any((u:=X*q*M[k-i])*max(A*R,R**(2*i))<=B and 2*u*q*R**(2*i)<=3*B and u*q*y*max(A,R**(2*i))<=B*den for i in range(k+1))
def outer(s,m):
    k=856-s;y=3**s;q=2*m*y-1
    return any(2*X*q*q*O[k-i]*max(A*R,R**(2*i))<=3*B for i in range(k+1))
inside=[];outside=[]
for s in range(680,730):
    Y=3**s;mit=next(m for m in range(1,10000,2) if gcd(m,3*H)==1 and all((2*Y*m-1)%p for p in P if p<=599))
    if not inner(s,1):inside.append(s)
    if not outer(s,mit):outside.append(s)
assert set(range(680,713))<=set(inside) and set(range(680,727))<=set(outside);assert inner(713,1) and not inner(713,2)
assert (2*3**713-1)%5==0 and 2*3**713-1>5
print('713 internal singleton q is composite (multiple of 5).');print('PASS scoped interior interval',min(inside),max(inside),'outside interval',min(outside),max(outside),'713 internal m<=1')
