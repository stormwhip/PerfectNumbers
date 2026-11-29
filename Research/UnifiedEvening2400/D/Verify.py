"""Standalone integer replay; no factoring assumptions or third-party package."""
from pathlib import Path
from collections import deque, defaultdict, Counter
from fractions import Fraction as Q
from math import isqrt,gcd
import json,sys
P=Path(__file__).resolve().parent
T=30000; fixed={3,31,3229}; forbidden={7,11,19}; X=31**268*3229**102; B=10**2400

def primes(n):
 s=bytearray([1])*(n+1);s[:2]=b'\0\0'
 for p in range(2,isqrt(n)+1):
  if s[p]: s[p*p::p]=bytes(len(s[p*p::p]))
 return [i for i in range(2,n+1) if s[i]]
small=primes(T)[1:]; sm=set(small)
raw=json.loads((P/'Expanded.json').read_text()); graph={int(x):ys for x,ys in raw.items()}; rev=defaultdict(list)
# Primality of internal vertices only; replay recursively via a complete Pratt/Lucas certificate.
cert=json.loads((P/'PrimeProof.json').read_text()); proven={2}|sm
for x0,(a,ds) in sorted(cert.items(),key=lambda kv:int(kv[0])):
 x=int(x0); t=x-1; assert 1<a<x and pow(a,t,x)==1 and x not in proven
 for d in ds:
  assert d in proven and t%d==0 and gcd(pow(a,(x-1)//d,x)-1,x)==1
  while t%d==0:t//=d
 assert t==1;proven.add(x)
for x,ys in graph.items():
 assert x in proven and x not in fixed|forbidden
 for y in ys:
  assert y in proven and (x*x+x+1)%y==0 and y not in fixed;rev[y].append(x)

def ban(q):
 b=set(forbidden); queue=deque(b)
 while queue:
  for x in rev[queue.popleft()]:
   if x!=q and x not in b:b.add(x);queue.append(x)
 return b
# Unknown q baseline if it is absent from graph and exceeds T. Any other q in exceptions.
def upper(q,b):
 L=[x for x in small if x not in fixed and x not in b and x!=q]; a=Q(3,2)*Q(31,30)*Q(3229,3228)* (Q(q,q-1) if q else Q(T+1,T)); z=X; i=0
 while True:
  x=L[i] if i<len(L) else T+1
  if z*x*x>B:break
  z*=x*x; a*=Q(x*x+x+1,x*x);i+=1
 return a,i

def run():
 b0=ban(None); u,i=upper(None,b0); assert u<Q(1973,1000); print('generic:',len(sm-fixed-b0),i,'I<1973/1000')
 # Every possible interruption is a source in the graph. Include all small Euler bases too.
 assert all(y%3==1 for ys in graph.values() for y in ys if y not in forbidden)
 exc=sorted(x for x in (set(graph)|sm) if x%4==1 and x not in fixed|forbidden); counts=Counter(); live=[]
 for q in exc:
  b=ban(q)
  if any((q+1)%t==0 for t in b):counts['q+1']+=1;continue
  a,_=upper(q,b)
  if a<2:counts['abundance']+=1;continue
  counts['survivor']+=1;live.append(q)
 print('all explicit Euler candidates',len(exc),dict(counts),live)
 return live
def seal(live):
 A,rem=divmod((31**269-1)//30,3229); C=(3229**103-1)//3228
 assert rem==0 and A%3==2 and gcd(A,C*X*3)==1 and gcd(C,X)==1 and X*A*C>10**1508
 # Wider than the inherited h<=934, from the naked X*3^h budget alone.
 h=4; n=0
 while X*3**h<=B:
  assert gcd(A,(3**(h+1)-1)//2)==1;n+=1;h+=2
 print('ordinary exponent gcd checks',n,'last',h-2)
 for q in live:
  assert gcd(q,A*C)==1
  a=1;n=0
  while X*A*C*q**a<=B:
   assert gcd(A,(q**(a+1)-1)//(q-1))==1;a+=4;n+=1
  print('Euler gcd checks',q,n,'last',a-4)
 print('H=3 conditional bucket impossible; whole-key delta 0')
if __name__=='__main__':
 if not __debug__:raise RuntimeError('must not disable assertions')
 seal(run())
