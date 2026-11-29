"""Root 3, exactly two ordinary high bases: refine only coarse pairs while retaining the very same generic-domain definition."""
import sys,gzip
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from DeepSieve import graph,sm,proven,small,rev,deque
from CompleteSquares import all_outputs
from FiveTwoGraph import install29
from collections import defaultdict,Counter
from math import prod
from fractions import Fraction as Q
D=Path(__file__).resolve().parent; F={7,11,13,19,31};T=30000;J=lambda x:Q(x*x+x+1,x*x)

def readm():
 U=sorted((set(graph)|sm)-F-{3});R=[0]+U;E=[0]+[x for x in U if x%4==1];raw=gzip.decompress((D/'Root3H2.gz').read_bytes());n=(len(E)+7)//8;assert len(raw)==len(R)*n;out=[]
 for i,r in enumerate(R):
  m=int.from_bytes(raw[i*n:(i+1)*n],'little')
  while m:
   b=m&-m;m-=b;out.append((r,E[b.bit_length()-1]))
 return U,out

def run():
 U,pairs=readm();U=set(U);init=install29();fac=all_outputs(T)
 for x,ys in fac.items():
  for y in ys:rev[y].append(x)
 # Remove all new >T edge sources absent from old table, so generic class unchanged!
 reverse=defaultdict(set)
 for y,rs in rev.items():reverse[y]=set(rs)&U
 # a_q bounded by endpoint q/(q-1); accept q=0 as unknown >30000. r likewise.
 m=0
 while (T+1)**(2*(m+1))<=10**2400:m+=1
 const=Q(3,2)*J(T+1)**m; live=[]
 for r,q in pairs:
  skip={r,q};b=set(F);todo=deque(F)
  while todo:
   for x in reverse[todo.popleft()]:
    if x not in skip and x not in b:b.add(x);todo.append(x)
  if q and any((q+1)%p==0 for p in b):continue
  ex=b|skip|{3};allow=[x for x in small if x not in ex];a=const*(Q(r,r-1) if r else Q(T+1,T))*(Q(q,q-1) if q else Q(T+1,T))*prod(J(x) for x in allow)
  if a>=2: live.append((r,q,float(a)))
 print('raw and refined all-e pairs',len(pairs),len(live),live[:90]);return live
if __name__=='__main__':run()
