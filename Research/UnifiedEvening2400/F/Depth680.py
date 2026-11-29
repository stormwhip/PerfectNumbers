"""Independent second integer stage conditional on the received roughness R.
Tariff, boundary and exact subgroup residue search reconstructed without importing the builder.
"""
from math import gcd,isqrt,prod
from functools import cache
from itertools import accumulate
from collections import Counter
R=2+1714*1200000000;B=10**2400;X=3**856; W=3*X;A=(W-1)//2; Y=3**680;k=176; bans=(7,11,13,19,31)
assert __debug__
def prime(n):return n>1 and all(n%p for p in range(2,isqrt(n)+1))
sv=bytearray(b'\1')*250001;sv[:2]=b'\0\0'
for p in range(2,501):
    if sv[p]:sv[p*p::p]=bytes(len(sv[p*p::p]))
P=[i for i,b in enumerate(sv) if b]
tar=[];cap=15000**2
for p in P:
    if p>=15000:break
    if p in bans or p%3!=1:continue
    v=1;h=0
    while True:
        v*=3; inc=p**(v-1-h)
        if inc>=cap or any(pow(p,v,s)==1 if p%s!=1 else v%s==0 for s in bans):break
        tar.append(inc);h=v-1
M=[1,*accumulate(sorted(tar+[cap]*k)[:k],int.__mul__)]
def ok(m):
    q=2*Y*m-1
    for b in range(k+1):
        z=R**(2*b);a=X*q*M[k-b];
        if a*z<=B and a*A*R<=B and 2*a*q*z<=3*B and max(a*q*Y*z,a*q*Y*A)<=B*max(W,q)*(W//Y+4):return True
    return False
assert ok(4201) and not ok(4202); N=4201;counts=Counter();room=B//(X*M[k]);L=prod([2,3,*bans]);candidates=[]
# Sieve by direct remainders on m (not slicing like the author).
for m in range(1,N+1):
    if gcd(m,L)!=1:continue
    q=2*m*Y-1
    if any((2*(Y%p)*m-1)%p==0 for p in P if p>=5):continue
    candidates.append((m,q))
for m,q in candidates:
    maxh=0;size=1;budget=room//q
    while size<=budget:maxh+=1;size*=R
    orders=[o for o in range(5,maxh+1,2) if o%3 and (q-1)%o==0];
    if not orders:counts['no-order']+=1;continue
    if pow(2,q-1,q)!=1:counts['composite']+=1;continue
    counts['root']+=1
    for o in orders:
        assert q**(o-1)>budget
        gen=next(x for a in range(3,1024) if pow((x:=pow(a,(q-1)//o,q)),o,q)==1 and all(pow(x,j,q)!=1 for j in range(1,o) if o%j==0))
        for j in range(1,o):
            if gcd(j,o)!=1:continue
            r=pow(gen,j,q)
            assert not (r>=R and r**(o-1)<=budget and r%1714==1 and A%r==0)
assert counts=={'no-order':43,'composite':73,'root':3};print('PASS internal s=680 conditional on roughness',R,'H=4201; H+1 fails; classes',dict(counts))
