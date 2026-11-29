"""Cross-key two-high classification: a forced square path plus bit-vector bounds, with canonical omissions handled as missing edges rather than permanent bans."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveTwoGraph import install29
from DeepSieve import graph,rev,deque,sm,proven
from CompleteSquares import all_outputs
from fractions import Fraction as Q
from math import prod,isqrt
T=30000;B=10**2400;J=lambda x:Q(x*x+x+1,x*x)
paths={(13,4):[30941,433,37,7],(13,6):[5229043,31],(13,8):[1609669,31],(11,4):[5,31,331,7],(11,6):[43,631,307,733,19],(11,48):[43,631,307,733,19]}
paths.update({(11,16):[50544702849929377,123127,19],(11,18):[6115909044841454629,79,7],(7,4):[2801,43,631,307,733,19],(7,6):[4733,22406023,19],(7,24):[2551,79,43,631,307,733,19],(7,34):[4733,22406023,19]})
primeproof={6115909044841454629:(14,[2,3,7,11,19,37,590077,1772893]),1772893:(17,[2,3,11,37]),50544702849929377:(5,[2,3,11,17,61,7321,6304673]),6304673:(3,[2,11,17911])}
def prime(x):
 if x not in primeproof:return all(x%i for i in range(2,isqrt(x)+1))
 a,ds=primeproof[x];v=x-1
 if pow(a,v,x)!=1:return False
 for d in ds:
  if not prime(d) or v%d or gcd(pow(a,(x-1)//d,x)-1,x)!=1:return False
  while v%d==0:v//=d
 return v==1
from math import gcd

def root(p,e,P,G,ps):
 forb={7:{19},11:{7,19},13:{7,11,19,31}}[p];assert P[-1] in forb and (p**(e+1)-1)//(p-1)%P[0]==0
 for x in P:assert prime(x)
 for x,y in zip(P,P[1:]):
  assert (x*x+x+1)%y==0;G.setdefault(x,set()).add(y)
 R={}
 for x,v in G.items():
  if x==p:continue
  for y in v:R.setdefault(y,[]).append(x)
 U=(set(G)|set(ps))-forb-{p};n=0
 while p**e*(T+1)**(2*(n+1))<=B:n+=1
 const=Q(p**(e+1)-1,(p-1)*p**e)*J(T+1)**n;live=set();cnt=0
 for x in P[:-1]:
  for role in ('r','q'):
   if role=='q' and (x%4!=1 or any((x+1)%y==0 for y in forb)):continue
   L=[0]+sorted(y for y in U if x!=y and (role=='q' or y%4==1));I={y:i for i,y in enumerate(L)};M=(1<<len(L))-1;b=dict.fromkeys(forb,M);todo=deque(b)
   while todo:
    y=todo.popleft();m=b[y]
    for z in R.get(y,()):
     if z==x:continue
     delta=m&~b.get(z,0)
     if z in I:delta&=~(1<<I[z])
     if delta:b[z]=b.get(z,0)|delta;todo.append(z)
   candidates=set(ps)-forb-{x,p};base=const*Q(x,x-1)*prod(J(z) for z in candidates if not b.get(z,0));d={}
   for z in candidates:
    t=M^b.get(z,0)
    if t in (0,M):continue
    while t:
     k=t&-t;t-=k;d.setdefault(k.bit_length()-1,[]).append(z)
   for i,z in enumerate(L):
    if b.get(P[0],0)>>i&1:continue
    q=x if role=='q' else z
    if q and any((q+1)%y==0 for y in forb):continue
    r=z if role=='q' else x
    u=base*prod(J(t) for t in d.get(i,[]))*(Q(z,z-1) if z else Q(T+1,T))
    if z in ps:u/=J(z)
    cnt+=1
    if u>=2:live.add((r,q))
 print(p,e,'comparisons',cnt,'survivors',len(live),sorted(live)[:120],flush=True);return live
if __name__=='__main__':
 install29();fac=all_outputs(T);G={x:set(ys) for x,ys in graph.items()}
 for x,ys in fac.items():G.setdefault(x,set()).update(ys)
 for (p,e),P in paths.items():
  S=root(p,e,P,G,sorted(fac))
  if p==7:
   for r,q in S:
    assert r not in {3,13,61,97} and q not in {3,13,61,97}
    assert (q+1)%3==0 or (q+1)%13==0
    # If 13 is forced, its square forces 3 and 61. If 3 is forced, its square forces 13.
    assert (3**2+3+1)%13==0 and (13**2+13+1)%(3*61)==0 and (61**2+61+1)%(3*97)==0 and (97**2+97+1)%3==0
   print('final 3-capacity contradiction for all root-seven pairs',p,e)
  elif (p,e)!=(11,4):assert not S
