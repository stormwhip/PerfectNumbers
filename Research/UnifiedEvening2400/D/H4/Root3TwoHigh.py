"""Complete H=2 bucket for exact 3^6 and 3^12; use a forced-child path to attach one named interrupter, then saturate all choices of the other."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));import Root3Slots as t
from collections import defaultdict,deque
from math import isqrt,prod
from fractions import Fraction as Q
F=t.F

def main():
 t.init();G=t.graph;R=t.rev
 # Prime identities: trial divide all explicit path nodes <= 33 million. No complete factorization is needed.
 path6=[1093,398581,1621,7];path12=[797161,151,7];paths=[path6,path12]
 for e,path in [(6,path6),(12,path12)]:
  assert (3**(e+1)-1)//2%path[0]==0 and all(all(x%i for i in range(2,isqrt(x)+1)) for x in path)
  for x,y in zip(path,path[1:]):
   assert (x*x+x+1)%y==0
   if y not in G.get(x,[]):G.setdefault(x,[]).append(y);R[y].append(x)
 U=sorted((set(G)|set(t.ps))-F-{3});alls=set(U);rolecount=defaultdict(int);live=[]
 for e,P in [(6,path6),(12,path12)]:
  for fixed in P[:-1]:
   # An actual source must be either the one allowed extra high or Euler to break this path.
   for role in ('r','q'):
    if role=='q' and (fixed%4!=1 or any((fixed+1)%p==0 for p in F)):continue
    L=[0]+[x for x in U if x!=fixed and (role=='q' or x%4==1)]
    # Search all pair masks at once with a reversed forbidden graph, accumulating allowed-square support masks.
    idx={x:i for i,x in enumerate(L)};M=(1<<len(L))-1;bs=dict.fromkeys(F,M);todo=deque(F)
    while todo:
     y=todo.popleft();m=bs[y]
     for x in R[y]:
      if x in {3,fixed}:continue
      new=m&~bs.get(x,0)
      if x in idx:new&=~(1<<idx[x])
      if new:bs[x]=bs.get(x,0)|new;todo.append(x)
    # Count large squares independently by the rudimentary mass budget.
    n=0
    while 3**e*(t.T+1)**(2*(n+1))<=t.B:n+=1
    a0=Q(3**(e+1)-1,2*3**e)*Q(fixed,fixed-1)*t.J(t.T+1)**n
    # Only a few labels alter the support of smaller prior roots; compute every exact rational in each surviving class.
    full=sorted(set(t.ps)-{3,fixed}-F);genericprod=prod(t.J(x) for x in full if bs.get(x,0)==0)
    var=[(x, M^bs.get(x,0)) for x in full if 0<bs.get(x,0)<M];maps=defaultdict(list)
    for x,v in var:
     while v:
      b=v&-v; v-=b;maps[b.bit_length()-1].append(x)
    # It suffices to test the five primitive forbidden divisors here; larger closure-implied divisors would only tighten the bound.
    for i,x in enumerate(L):
     q=fixed if role=='q' else x
     if q and any((q+1)%p==0 and bs.get(p,0)>>i&1 for p in F):continue
     if any(bs.get(p,0)>>i&1 for p in (P[0],fixed)):continue
     upper=a0*genericprod*prod(t.J(p) for p in maps[i])*(Q(x,x-1) if x else Q(t.T+1,t.T))
     if x in t.ps:upper/=t.J(x) # x was always retained as nonban
     if upper>=2:live.append((e,role,fixed,x,float(upper)))
     rolecount[e,role]+=1
 assert not live
 print('candidate comparisons',dict(rolecount),'survivors',len(live),live[:80]);return live
if __name__=='__main__':main()
