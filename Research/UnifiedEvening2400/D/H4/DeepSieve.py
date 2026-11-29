"""Incremental certified graph. Every named/named pair eliminated en bloc, then reprice only single-generic cases."""
from pathlib import Path
import sys,json
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveSquare import *
from Stripped import possible
D=Path(__file__).resolve().parent

def install():
 C=json.loads((D/'MorePrimes.json').read_text());M=json.loads((D/'More.json').read_text()); t=set(proven)
 for k,(a,ds) in sorted(C.items(),key=lambda kv:int(kv[0])):
  n=int(k)
  if n in t:continue
  u=n-1;assert pow(a,u,n)==1
  for f in ds:
   assert f in t and u%f==0 and gcd(pow(a,(n-1)//f,n)-1,n)==1
   while u%f==0:u//=f
  assert u==1;t.add(n)
 for k,ys in M.items():
  x=int(k); assert x in t and x not in fixed|forbidden
  fs=set(graph.get(x,[]));graph[x]=sorted(fs|set(ys))
  for y in set(ys)-fs:
   assert y in t and (x*x+x+1)%y==0 and y not in fixed
   rev[y].append(x)

 return t

def run_deep():
 install(); L=sorted((set(graph)|sm)-fixed-forbidden); b0=ban(None);u=upper(None,b0)[0]*qmax**3;assert u<2
 # Account for added named positions by exact negative-support test, including the 3 row.
 assert possible(3,0)==1 and all(possible(p,0)==1 and (p%4!=1 or possible(p,1)==1) for p in L)
 out=[]
 for x in L:
  b=ban(x)
  if upper(x,b)[0]*qmax**2<2:continue
  assert upper(x,b|{5})[0]*qmax**2<2
  for role in ['r','q']:
   if role=='q' and (x%4!=1 or any((x+1)%t==0 for t in b)):continue
   if x==5:raise AssertionError('5 cannot be used as a named pivot in this proof')
   lower=F0*J(5)*(Q(x+1,x) if role=='q' else J(x))
   ban2=forbidden|{p for p in sm-fixed-{5,x} if lower*J(p)>2}
   b2=ban_from(x,frozenset(ban2));u=upper(x,b2)[0]*qmax**2
   if 5 in b2 or x in b2 or lower>2 or u<2:continue
   if role=='q' and any((x+1)%t==0 for t in b2):continue
   out.append((role,x,b2));print(role,x,float(u),'small bases',len(sm-b2))
 assert {(role,x) for role,x,_ in out}=={('r',29),('q',29)}
 print('explicit / explicit',len(L),sum(x%4==1 for x in L),'boundaries',Counter(role for role,_,_ in out));return out
if __name__=='__main__':run_deep()
