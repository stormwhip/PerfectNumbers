"""Independent terminal arithmetic after reduction to H=5, 3^2, 5 Euler, b=61,w=73,y=13.
Instead of factoring every square output or checking 160k high candidates, prove zero A-repair
for every high <=M and each possible single-target residual. Compute roots via direct gcd stripping.
"""
from fractions import Fraction as Q
from math import prod,gcd,isqrt
from functools import cache
M=2_000_000;X=31**268*3229**102;A=(31**269-1)//(30*3229);C=(3229**103-1)//3228;B=10**2400;K=X*A*C;fixed=(3,31,3229,13,61,73);forbid=(7,11,19);assert __debug__
sv=bytearray(b'\1')*(M+1);sv[:2]=bytes(2)
for j in range(2,isqrt(M)+1):
    if sv[j]:sv[j*j::j]=bytes(len(sv[j*j::j]))
ps=[p for p in range(3,M+1,2) if sv[p]]
subsmall=[2,*[p for p in ps if p<5101]]
@cache
def lcm(h):
    ans=1
    for p in subsmall:
        if p>h:break
        d=p
        while d*p<=h:d*=p
        ans*=d
    return ans

def prime64(n):
    assert 2<n<2**64 and n%2==1;u=n-1;s=0
    while u%2==0:s+=1;u//=2
    return all(a%n==0 or pow(a,u,n)==1 or any(pow(a,u*2**k,n)==n-1 for k in range(s)) for a in (2,325,9375,28178,450775,9780504,1795265022))

def exact_root(z,k):
    y=1<<((z.bit_length()+k-1)//k)
    while True:
        n=((k-1)*y+z//y**(k-1))//k
        if n>=y:return y
        y=n

# One fully unknown positive target g is left. Stripping ALL fixed targets, the residual of a
# possible small-square row must be g^j (never 1). Recover its radical without factoring.
labels=set(ps)-set(fixed)-{5,*forbid};bb=prod(forbid); F=prod(fixed);powercases=0
for p in ps:
    if p%3!=2 or p==5:continue
    rem=p*p+p+1
    if gcd(rem,bb)!=1:continue
    while (s:=gcd(rem,F))!=1:rem//=s
    assert rem!=1
    if prime64(rem):labels.add(rem);continue
    for h in range(2,rem.bit_length()):
        a=exact_root(rem,h)
        if a>2 and a**h==rem and prime64(a):labels.add(a);powercases+=1;break
# All labels tested as possible high base; modular LCM test covers all geometric-sum lengths.
for p in sorted(labels|{61,73}):
    assert A%p
    room=B//(K if gcd(p,A*C)==1 else X); lo=0;hi=5100
    while hi-lo>1:
        m=(hi+lo)//2
        if p**m>room:hi=m
        else:lo=m
    assert gcd(pow(p,lcm(lo+1),A)-1,A)==1
J=lambda p:Q(p*p+p+1,p*p); bound=Q(13,9)*Q(6,5)*Q(31,30)*Q(3229,3228)*J(13)*Q(61,60)*Q(73,72)*Q(M+1,M)
h=0
while X*(M+1)**(2*h+2)<=B:h+=1
bound*=J(M+1)**h;assert bound<2
print('PASS 61,73,13 terminal independently,',len(labels),'named generic candidates,',powercases,'proper-power cases,',h,'large squares; exact bound <2.')
