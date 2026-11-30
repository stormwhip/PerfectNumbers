"""Strict 17-leaf dual/true-support receipts for (2,8),(8,2): all 16 small masks, split mask 9 on 31. Exact denominators 8; recompute all chosen-integer inequalities, no optimization."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from DualOptimize import *

def checkpair(n):
 assert __debug__ and n in ('2,8','8,2');a=json.loads((HERE/'DualMask13.json').read_bytes())[n];hyper=json.loads((HERE/'HyperMask.json').read_bytes())[n]['31'];ct={};
 for k in range(16):
  if k in (1,5):
   w={int(z):v for z,v in a[str(k)][1].items()};m=Model(n,'mask13',k);v,_=m.solve(w,8);assert v>B**8;ct[str(k)]=(len(str(v))-1)//8
  elif k==9:
   import DualOptimize as D
   old=D.SM;D.SM=(*SM,31)
   try:
    for j in range(2):
     w={int(z):v for z,v in hyper[j][2].items()};m=Model(n,'mask14',k|(j<<4));v,_=m.solve(w,8);assert v>B**8;ct['9:'+str(j)]=(len(str(v))-1)//8
   finally:D.SM=old
  else:
   ps=[z for j,z in enumerate(SM) if k>>j&1];ab=[z for z in SM if z not in ps];res=supported(n,ps,ab,mode='mask13',refine=True,plain=True);assert res[0]!='open';ct[str(k)]=res[0]
 return ct
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);d={n:checkpair(n) for n in ['2,8','8,2']};(HERE/'TwoPairs.json').write_text(json.dumps(d));print(d)
