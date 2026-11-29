"""Independent tariff replay for the interior emitter. Match/charge children via actual integer tests."""
from math import prod,gcd,isqrt
from itertools import accumulate
B=10**2400;X=3**856;A=(3*X-1)//2; W=3*X;R=100097600002;ban={7,11,13,19,31};L=15000;K=L*L
assert __debug__
ps=[n for n in range(2,L+1) if all(n%j for j in range(2,isqrt(n)+1))]
G=lambda p,n:(p**(n+1)-1)//(p-1)
active=[p for p in ps if p%3==1 and gcd(G(p,2),prod(ban))==1 and p not in ban]
taken=set(); own={}
for p in active:
    H=(p*p+p+1)//3;d=H; cand=set()
    for j in ps:
        if j*j>d:break
        if d%j==0:cand.add(j)
        while d%j==0:d//=j
    if d>1:cand.add(d)
    valid=[t for t in cand if t<R and t%3==1 and gcd(t*t+t+1,prod(ban))>1 and t not in taken]
    if valid:
        t=max(valid);assert all(t%v for v in range(2,isqrt(t)+1)) and H%t==0 and A%t and t not in active and t not in ban
        own[p]=t;taken.add(t)
assert len(own)==len(taken)==219
# Construct all cheaper-than-cap true units; if first-unit has become expensive, subsequent cheap differences may be supplied anyway (relax precedence).
items=[]
for p in active:
    z=1
    for j in range(1,8):
        if p**(2*z)>=K:break
        if gcd(G(p,3*z-1),prod(ban))>1:break
        price=p**(2*z)*(own.get(p,1)**2 if z==1 else 1)
        if price<K:items.append(price)
        z*=3
M=[1,*accumulate(sorted(items+[K]*856)[:856],int.__mul__)]
# Every q candidate with q>=this verified prefix bound is safe for the monotone inequalities.
# Testing more tiny factors only imposes true necessary conditions; choose first actual remaining m.
closed=[]
for s in range(680,857):
    Y=3**s;k=856-s
    m=next(m for m in range(1,10000,2) if gcd(m,3*prod(ban))==1 and all((2*Y*m-1)%p for p in ps if p<=599));q=2*Y*m-1
    for i in range(k+1):
        ri=R**(2*i);u=X*q*M[k-i];den=max(W,q)*(W//Y+4)
        if max(u*A*R,u*ri)<=B and 2*u*q*ri<=3*B and max(u*q*Y*A,u*q*Y*ri)<=B*den:break
    else:closed.append(s)
assert set(range(680,699))<=set(closed),closed
print('PASS distinct 219 children; independent interior depths closed:',closed)
