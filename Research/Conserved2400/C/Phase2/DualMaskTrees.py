"""Transverse support split on 31 and 67, cheap/expensive supplier columns. Search per branch with finite exact sparse dual price. Nonclosed pattern is retained, never pruned."""
from pathlib import Path
from itertools import product
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from DualOptimize import *
import DualOptimize as Mod

def build(n,mode,m0,extra_s):
 orig=Mod.SM;Mod.SM=(*SM,*extra_s);tab={}
 try:
  for subset in range(1<<len(extra_s)):
   m=Model(n,mode,m0|(subset<<4),head=96);v,w=m.optimize(8,64);tab[str(subset)]=[(len(str(v))-1)//8,w,v>B**8]
 finally:Mod.SM=orig
 return tab
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);out={};n='2,30';mode=sys.argv[1];extras=list(map(int,sys.argv[2:]));dest=HERE/('DTree'+mode+'x'.join(map(str,extras))+'.json')
 for m in [1,5,9]:
  x=build(n,mode,m,extras);print(m,[(a,v[0],v[-1]) for a,v in x.items()],flush=True);out[str(m)]=x;dest.write_text(json.dumps(out))
