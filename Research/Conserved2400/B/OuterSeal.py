"""Outer s=856 no-five certificates with arbitrary composite support tests. A packet's values are hints only; validity follows from rechecked inequalities on the complete disjunction."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from RobustEnd import *

def check(cell):
 path=HERE/f'Outer{cell}.json';groups=json.loads(path.read_bytes());assert type(groups)==list and len(groups)==len(set(groups)) and all(type(u) is int and 1<u<Q for u in groups)
 lam,mode,top,_=PREF[cell];c=Model(cell,lam,mode,top);n=c.solve(free=prod(groups))[0];bounds=[c.solve(scope=g)[0] for g in groups];floor=min([n,*bounds]);assert floor>2400,(cell,n,bounds)
 print('s856 external no5',cell,'scopes',len(bounds)+1,'floor',floor,flush=True);return floor
if __name__=='__main__':
 assert __debug__
 for i in (list(map(int,sys.argv[1:])) or [11]):check(i)
