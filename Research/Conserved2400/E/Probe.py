"""Re-root a frozen forest on the six unfinished heads. Optional small forced primes."""
import sys,json
from pathlib import Path
D=Path(__file__).resolve().parents[2]/'JointFrontier2400/Agents/D';sys.path.insert(0,str(D))
from Deep import T,Q,graph,tr,old,Recheck,cache,C,B,child_domain,exact_absence_bound,prime,FACT,ROOT
from math import prod
SMALL=[p for p in range(3,100000,2) if prime(p)] + [1566031,22497571,69518231,4789973,1686625754287,3331178111,4357523,60554071,38619629]
check0=cache(Recheck(old['ecpp'],old['pocklington']).prime)
def check(p):return prime(p) if p<2**64 or p in Q.values() else check0(p)
def run(f,k,rows=None,hd=None):
 q=Q[f];P=[(7,34),(T,f)];pk=rows or child_domain(P,(19,),q)[0][str(k)];s=C.State(pk);assert s.bad==(19,) and not s.conflict
 r,e=graph(s);r=sorted(set(r)|{p for p in FACT[f]+ROOT+SMALL if p not in s.rows and not s.D%p});e=[(p,z) for p,z in e if p not in r];hd=hd or tr['head'];C.validate_forest(s,r,e,hd,check);a=C.Forest(s,r,e,hd).lower()[0];print('SCORE',f,k,len(str(a))-1,flush=True)
 if a>B:
  b=exact_absence_bound(pk,r,e,hd,s.bad,B);assert b>B;print('WIN',f,k,len(str(a))-1,len(str(b))-1,flush=True)
 return a>B
if __name__=='__main__':
 assert __debug__
 for f in map(int,sys.argv[1:]):
  ks={6:[18,16,14,12,10,8,6,4,2],4:[22,20,18,16,14,13,12,10,9,6,5,4,2,1],1:[108,106,104,102,100],16:[102,100,96,93,91,89,88],22:[96,92,91,89,88]}[f]
  opts,_=child_domain([(7,34),(T,f)],(19,),Q[f]);
  for k in ks:
   if str(k) in opts:run(f,k,opts[str(k)])
