"""Complete remaining two-high (11,4) terminal pairs with exact negative-target valuation and square support. Avoid case counts for overlapping bottlenecks."""
import sys
from pathlib import Path
from fractions import Fraction as Q
from math import prod,gcd
from collections import deque,defaultdict
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from OtherKeys import root,paths,install29,all_outputs,graph,J,B

def main():
 _,ps=install29();fac=all_outputs(330000);G={x:set(ys) for x,ys in graph.items()};
 for x,ys in fac.items():G.setdefault(x,set()).update(ys)
 # Use frozen 30000 price threshold for preliminary classification; expanding supports only shrinks candidates unless new anonymous interruption labels appear. Here finite candidates apply because prior proof forces them already.
 fac0=all_outputs(30000);G0={x:set(ys) for x,ys in graph.items()};
 for x,ys in fac0.items():G0.setdefault(x,set()).update(ys)
 live=root(11,4,paths[11,4],G0,sorted(fac0));assert all(r and q for r,q in live);forb={7,19};se=16105;assert se==(11**5-1)//10
 surviving=0
 for r,q in sorted(live):
  R=defaultdict(set)
  for x,ys in G.items():
   if x in {r,q,11}:continue
   for y in ys:R[y].add(x)
  b=set(forb);todo=deque(b)
  while todo:
   for x in R[todo.popleft()]:
    if x not in b:b.add(x);todo.append(x)
  D=prod(b);skip={r,q,11};req={5,3221};
  if req&b or gcd(q+1,D)>1:continue
  lo=Q(se,11**4)*Q(r**5-1,(r-1)*r**4)*Q(q+1,q)*prod(J(z) for z in req-skip)
  if lo>2:continue
  # All q,r negative mod3 and exponent valuation capacities can be obtained from only the exact other row and fixed row.
  rows=[]
  for z,a,step in [(r,4,2),(q,1,4)]:
   L=[]
   while 11**4*z**a<=B:
    s=(z**(a+1)-1)//(z-1)
    if gcd(s,D)==1:L.append((a,s,z**a))
    a+=step
   rows.append(L)
  rr=[]
  for h,sr,powr in rows[0]:
   if q%3==2 and se*sr%q:continue
   for a,sq,powq in rows[1]:
    if 11**4*powr*powq>B:continue
    if sr*sq%3221:continue
    if q%3==2 and se*sr%powq:continue
    if r%3==2 and se*sq%powr:continue
    rr.append((h,a))
  surviving+=len(rr);print('11,4',r,q,'allowed (h,a)',len(rr),'sample',rr[:8],flush=True)
 assert surviving==0;print('(11,4) H=2 has no survivors')
if __name__=='__main__':main()
