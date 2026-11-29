"""H=4 with 3 high, q>T not a graph source: enumerate possible fourth high primes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));from Verify import *

def run():
 # If neither q nor fourth high r interrupts the graph or is small, impossible.
 u,_=upper(None,ban(None)); assert u*Q(T+1,T)<2
 # Account for r by treating r as the sole interrupted base; price q generically.
 live=[]
 for r in sorted((set(graph)|sm)-fixed-forbidden):
  u,_=upper(r,ban(r))
  if u*Q(T+1,T)>=2:live.append(r)
 assert len(live)==27
 print('r for generic q:',len(live),live)
 qs=[]
 for q in sorted(x for x in (set(graph)|sm)-fixed-forbidden if x%4==1):
  b=ban(q)
  if not any((q+1)%t==0 for t in b) and upper(q,b)[0]*Q(T+1,T)>=2:qs.append(q)
 assert qs==[17,29,53,61,2212009,3348577]
 print('q for generic r:',qs)
 return live
if __name__=='__main__':run()
