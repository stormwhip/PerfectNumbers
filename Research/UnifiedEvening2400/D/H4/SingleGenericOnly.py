"""H5 with 3 high: rule out >=2 generic positions by direct cross-application of H4 upper bounds with one extra generic premium."""
import sys
from pathlib import Path
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from DeepSieve import *
from Stripped import A,C,K
from math import prod

def run():
 install();L=sorted((set(graph)|sm)-fixed-forbidden);assert upper(None,ban(None))[0]*qmax**3<2
 survivors=[]
 for x in L:
  b=ban(x)
  if upper(x,b)[0]*qmax**2<2:continue
  assert upper(x,b|{5})[0]*qmax**2<2
  for role in ['q','r']:
   if role=='q' and (x%4!=1 or any((x+1)%p==0 for p in b)):continue
   assert x!=5
   lo=F0*J(5)*(Q(x+1,x) if role=='q' else J(x)); f=forbidden|{z for z in sm-fixed-{x,5} if lo*J(z)>2}
   b2=ban_from(x,frozenset(f))
   if x in b2 or 5 in b2 or lo>2 or upper(x,b2)[0]*qmax**2<2:continue
   if role=='q' and any((x+1)%p==0 for p in b2):continue
   survivors.append((role,x))
 assert set(survivors)=={('q',29),('r',29)}
 assert Q(19999,10000)*Q(330001,330000)<2
 print('2 generic positions at deep threshold leave',survivors,'and both generic at enlarged threshold cannot reach 2');return survivors
if __name__=='__main__':run()
