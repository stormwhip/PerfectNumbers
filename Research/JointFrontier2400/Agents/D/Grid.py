"""Enumerate actual three-pivot prefixes for f=24, not a Cartesian product of two projections."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Slim import ROOT,FACT,prime,T,child_domain,build,C,B,old,Recheck,cache,exact_absence_bound
from Leaf import sig
Q=369182413416614361459515514121;R=2127431041
assert sig(T,24)%sig(T,4)==0 and sig(T,4)==5*19235220987001*Q and all(prime(z) for z in (Q,R))
FACT[24]=[5,101,19235220987001,Q]
if __name__=='__main__':
 assert __debug__;P=[(7,34),(T,24)];oo,rt=child_domain(P,(19,),Q);ck=cache(Recheck(old['ecpp'],old['pocklington']).prime);hi={25,29,30};oldr={54,65,69,74,76,77,84,86,90,92,93,94,97,98}
 def check(p):return prime(p) if p in FACT[24] or p in ROOT else ck(p)
 for h in sorted(set(map(int,oo))-hi,reverse=True):
  vv,tt=child_domain(oo[str(h)],(19,),R);closed=[];remain=[];inherited=[]
  for k,pk in vv.items():
   if int(k) in oldr:inherited.append(int(k));continue
   s=C.State(pk);r,e=build(s,24);assert not s.conflict and s.bad==(19,);C.validate_forest(s,r,e,16,check);a=C.Forest(s,r,e,16).lower()[0];b=exact_absence_bound(pk,r,e,16,s.bad,B);(closed if min(a,b)>B else remain).append(int(k))
  print(json.dumps(dict(h=h,tail=tt,direct=len(vv),inherited=inherited,excluded=closed,remain=remain)),flush=True)
