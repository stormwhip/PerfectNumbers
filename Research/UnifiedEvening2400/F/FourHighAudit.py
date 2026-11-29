"""Independent final H=4 graph and bounds: exact roles, graph orders, generic exception.
Starts from third high 3 (otherwise not applicable). Imports no author code or numerical outputs.
Use proof of 3 present and 3^2 impossible separately. All graphs are partial divisibility assertions.
"""
from pathlib import Path
import json
from fractions import Fraction as Q
from math import prod,isqrt,gcd
from collections import defaultdict,deque
from functools import cache
H=Path(__file__).resolve().parent.parent/'D';S=H/'H4'; load=lambda p:json.loads(p.read_bytes());B=10**2400;X=31**268*3229**102;A=(31**269-1)//(30*3229);C=(3229**103-1)//3228;K=X*A*C;fixed={3,31,3229};bad={7,11,19};base=Q(3,2)*Q(31,30)*Q(3229,3228); J=lambda p:Q(p*p+p+1,p*p); T=30000
assert __debug__ and gcd(X,A*C)==gcd(A,C)==1 and A%3==2
sv=bytearray(b'\1')*1000001;sv[0:2]=b'\0\0'
for p in range(2,1001):
    if sv[p]:sv[p*p::p]=bytes(len(sv[p*p::p]))
cp=[i for i,z in enumerate(sv) if z][1:];small=[z for z in cp if z<=T];smallset=set(small)
proof={}
for file in (H/'PrimeProof.json',S/'MorePrimes.json'):proof.update(load(file))
data=load(S/'Atlas29.json');proof.update(data['primes']);last=129433159704359422711
proof.update({'12369941':[2,[2,5,11,59,953]],str(last):[6,[2,3,5,23,59,631,45259,12369941]]})
@cache
def proved(n):
    if n<=10**6:return bool(sv[n])
    g,qs=proof[str(n)];assert pow(g,n-1,n)==1;r=n-1
    for q in qs:
        assert q<n and proved(q) and r%q==0 and gcd(pow(g,(n-1)//q,n)-1,n)==1
        while r%q==0:r//=q
    return r==1
edges=set(); origins=set()
def add(x,y):
    assert x not in fixed|bad and proved(x) and proved(y) and (x*x+x+1)%y==0;edges.add((x,y));origins.add(x)
for file in (H/'Expanded.json',S/'More.json'):
    for x,ys in load(file).items():
        origins.add(int(x))
        for y in ys:add(int(x),y)
rev=defaultdict(set)
for x,y in edges:rev[y].add(x)
def bans(x,initial):
    b=set(initial);q=list(b)
    while q:
        for s in rev.get(q.pop(),()):
            if s!=x and s not in b:b.add(s);q.append(s)
    return b
@cache
def no_repair(z):
    # All allowable high and Euler lengths divide this LCM, so exact geometric gcd independently of role.
    Z=X if gcd(z,A*C)!=1 else K;pw=z;h=0
    while Z*pw<=B:pw*=z;h+=1
    assert A%z and gcd(pow(z,index(h+1),A)-1,A)==1
@cache
def index(h):
    v=1
    for p in [2,*cp]:
        if p>h:break
        t=p
        while t*p<=h:t*=p
        v*=t
    return v

def rank(x,b):
    holes=b|fixed|{x};masses=X;ns=[3,31,3229,x or T+1];ds=[p-1 for p in ns];i=0
    for p in [p for p in small if p not in holes]+[T+1]*400:
        if masses*p*p>B:break
        masses*=p*p;ns.append(p*p+p+1);ds.append(p*p);i+=1
    return Q(prod(ns),prod(ds))

first=sorted((origins|smallset)-fixed-bad);no_repair(3)
for z in first:no_repair(z)
G=Q(T+1,T); F0=Q(121,81)*J(31)*Q(3230,3229)
assert rank(0,bans(0,bad))*G*G<2
survivors=[]
for x in first:
    b=bans(x,bad)
    if rank(x,b)*G<2:continue
    assert rank(x,b|{5})*G<2 and x!=5
    initial=b
    for role in ['r','q']:
        if role=='q' and (x%4!=1 or any((x+1)%p==0 for p in initial)):continue
        mn=F0*J(5)*(J(x) if role=='r' else Q(x+1,x));b=bans(x,bad|{z for z in smallset-fixed-{5,x} if mn*J(z)>2})
        if x in b or 5 in b or mn>2 or rank(x,b)*G<2:continue
        if role=='q' and any((x+1)%p==0 for p in b):continue
        survivors.append((role,x))
assert survivors==[('r',29),('q',29)],survivors
print('Deep graph survivors',survivors,flush=True)
hi=data['T'];ps=[p for p in cp if p<=hi]; chain=[1163,1353733,19705316011,last,7]
for x,y in [(int(x),y) for x,y in data['edges'].items()]+list(zip(chain,chain[1:])):
    assert x not in {5,29};add(x,y);rev[y].add(x)
for z in sorted((origins|set(ps))-fixed-bad):no_repair(z)
lower=F0*J(5)*Q(30,29);b=bans(29,bad|{p for p in ps if p not in fixed|{5,29} and lower*J(p)>2});allowed=[p for p in ps if p not in fixed|{5,29} and p not in b]
assert gcd(A*C,3*5*29*prod(allowed))==1 and all(A%p and C%p for p in cp)
z=K*81*25*29;v=base*Q(29,28)*Q(hi+1,hi)*J(5);k=0
for p in allowed+[hi+1]*400:
    if z*p*p>B:break
    z*=p*p;v*=J(p);k+=1
n=0
while X*(1000001)**(2*n+2)<=B:n+=1
v*=J(1000001)**n;assert v<Q(19999,10000);print('H4 final surviving generic outside/inside paid ranks',k,n,'U < 19999/10000; PASS')
