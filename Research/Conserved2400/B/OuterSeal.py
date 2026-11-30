"""Outer s=856 no-five certificates with arbitrary composite support tests. A packet's values are hints only; validity follows from rechecked inequalities on the complete disjunction."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from RobustEnd import *

OPTIONS={4:(8000,'bank',200),1:(3800,'new',150),2:(3800,'new',150),3:(3800,'new',150),8:(6000,'new',200),9:(8000,'new',240),10:(6500,'new',200)}
def check(cell):
 path=HERE/f'Outer{cell}.json';groups=json.loads(path.read_bytes());assert type(groups)==list and len(groups)==len(set(groups)) and all(type(u) is int and 1<u<Q for u in groups)
 lam,mode,top=OPTIONS.get(cell,PREF[cell][:3]);c=Model(cell,lam,mode,top);n=c.solve(free=prod(groups))[0];bounds=[c.solve(scope=g)[0] for g in groups]
 if cell==4:
  # A positive signed prime means presence is forced by checking its absence, a negative sign vice versa.
  hard=[g for g,v in zip(groups,bounds) if v<=2400];bounds=[v for v in bounds if v>2400];P=[];F=[]
  for z in [47,-53,-71,67,-103,-107,131,-139,-151,-163,-167,-173,-179,-181,-191,-193,-199,89,79,61,59,-83,-97,101,-127,-149,43,73,109,113,137,157,197,0]:
   t=abs(z);assert not t or (prime(t) and t not in P+F);alt=Model(4,lam,mode,top,require=P+([t] if z<0 else []),extra=F+([t] if z>0 else []));low=min(alt.solve(scope=g)[0] for g in hard);assert low>2400,(z,low);bounds.append(low);Model.nodeopts.cache_clear()
   if z:(P if z>0 else F).append(t)
 floor=min([n,*bounds]);assert floor>2400,(cell,n,bounds)
 print('s856 external no5',cell,'scopes',len(bounds)+1,'floor',floor,flush=True);return floor
if __name__=='__main__':
 assert __debug__
 for i in (list(map(int,sys.argv[1:])) or list(range(12))):check(i)
