"""Root-3 global structure: evaluate two potential non-square interruptions; each non-root high and Euler must be explicit or generic. No deductions imported from canonical 31."""
import sys
from pathlib import Path
from fractions import Fraction as Q
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveTwoGraph import install29
from CompleteSquares import all_outputs
from DeepSieve import rev,graph,J,deque,proven
from math import prod
F={19,7,11,31,13};T=30000;B=10**2400;ps=[];free={3};cache={}
def init():
 global ps
 install29();fac=all_outputs(T);ps=sorted(fac)
 for x,ds in fac.items():
  if x==3 or x in F:continue
  for y in ds:
   if y not in graph.get(x,[]):graph.setdefault(x,[]).append(y);rev[y].append(x)

def banned(skip):
 b=set(F);todo=deque(b)
 while todo:
  for t in rev[todo.popleft()]:
   if t not in skip and t!=3 and t not in b:b.add(t);todo.append(t)
 return b

def upper(r,q,e,b):
 # r and q can be 0 if outside the finite square-graph label set (then their own price is bounded by T+1). Include every source >T by split to avoid a cutoff error.
 if r in b or q in b or (r==q and r):return Q(0)
 if q and any((q+1)%t==0 for t in b):return Q(0)
 ex=b|{3,r,q};L=[p for p in ps if p not in ex];M=3**e;a=Q(3**(e+1)-1,2*M);a*=Q(r,r-1) if r else Q(T+1,T);a*=Q(q,q-1) if q else Q(T+1,T);i=0
 while True:
  x=L[i] if i<len(L) else T+1
  if M*x*x>B:break
  M*=x*x;a*=J(x);i+=1
 return a

def main():
 init(); L=sorted((set(graph)|set(ps))-F-{3});b0=banned(set()); print('generic',[(e,float(upper(0,0,e,b0))) for e in (6,12,856)])
 # We may restrict the other high to a finite prefix only if we also rigorously cap the complementary unknown q. First verify single generic branches.
 for e in (6,12,856):
  rr=[];qq=[]
  for x in L:
   b=banned({x})
   if upper(x,0,e,b)>=2:rr.append(x)
   if x%4==1 and upper(0,x,e,b)>=2:qq.append(x)
  print('e',e,'r for generic Euler',len(rr),rr[:35],'q for generic high',len(qq),qq[:35],flush=True)
if __name__=='__main__':main()
