"""Small ordinary budget when q is large. All huge unlabelled prime inputs affect abundance only."""
from math import isqrt,gcd
from functools import cache
from fractions import Fraction as F
from itertools import product
import sys
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parent))
from Emitter import X,p,s,A,C,B,R
assert __debug__
T=10**8;forbid={7,11,19};fixed={31,3229};caps={31:268,3229:101};sieve=bytearray(b'\1')*(T+1);sieve[:2]=b'\0\0'
for a in range(2,isqrt(T)+1):
 if sieve[a]:sieve[a*a::a]=bytes((T-a*a)//a+1)
# Beyond L, the sieve is used for membership of forced children only.
ps=[a for a in range(3,100001) if sieve[a]]
# All bases above T, including Euler if large; at most 300 under budget.
tail=F(T, T-300);assert T**300>=B
I=F((31**269-1)*(3229**103-1),30*3228*X)
@cache
def children(r,h):
    n=(r**(h+1)-1)//(r-1);a=n//(2 if h%2 else 1);z={}
    for d in ps:
        if d*d>a or d>10000:break
        if a%d:continue
        k=0
        while a%d==0:a//=d;k+=1
        z[d]=k
    if 2<a<=T and sieve[a]:z[a]=z.get(a,0)+1
    return z,F(n,r**h)

def bound(K,allow_euler=False):
    cap=10**K;nodes=0
    # State fixed small exact exponents, obligations from selected outputs, remaining bases >=minimum if not selected
    def dfs(known,need,mass,ab,minimum):
        nonlocal nodes
        nodes+=1
        if ab>=2:return # the two forced coarse blocks contain primes >T missing from the partial product
        pending=sorted(set(need)-known.keys()-fixed)
        if any(t<minimum for t in pending) or any(t in forbid for t in need):return
        if any(k>known[t] for t,k in need.items() if t in known) or any(need.get(t,0)>cap for t,cap in caps.items()):return
        if pending:r=max(pending,key=lambda t:t**((need[t]+1)//2*2));vals=[r];forced=True
        else:
            vals=ps;forced=False
            if ab*tail>=2:raise ArithmeticError(('open',known,minimum,nodes))
        for r in vals if forced else (*vals,100003):
            if not forced and (r<minimum or r in forbid|fixed or r in known) and r!=100003:continue
            if not forced:
                budget=cap//mass;k=0;b=r*r
                while b<=budget:k+=1;b*=r*r
                if ab*tail*F(r,r-1)**(k+int(allow_euler and all(not v%2 for v in known.values())))<2:break
                assert r!=100003,'free-prime scan exhausted'
            for start,step in [(max(2,((need.get(r,0)+1)//2)*2),2)]+([(1+4*((max(1,need.get(r,0))+2)//4),4)] if allow_euler and r%4==1 and all(not v%2 for v in known.values()) else []):
                h=start;power=r**h
                while mass*power<=cap:
                    out,f=children(r,h);ds=need.copy();ks={**known,r:h}
                    for t,k in out.items():ds[t]=ds.get(t,0)+k
                    dfs(ks,ds,mass*power,ab*f,minimum if forced else r+1)
                    h+=step;power*=r**step
    dfs({}, {},1,I,3);print('small budget >10^',K,'nodes',nodes,flush=True)
if __name__=='__main__':bound(int(sys.argv[1]),'--any' in sys.argv)
