"""Final 2,30 assembly: every small support mask exactly once. Uses verified numeric witnesses, no search. Key closure still requires all other stage cells and the archived root/shard projection."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from DualOptimize import Model
import DualOptimize as DM
import PathAbundance as PA

def unres(m):
 ps=[z for j,z in enumerate(SM) if m>>j&1];return supported('2,30',ps,[z for z in SM if z not in ps],mode='spec18',head=96,plain=True,refine=True)

def fromdual(m,w,mode='spec18',head=96):
 model=Model('2,30',mode,m,head=head);v,_=model.solve({int(z):x for z,x in w.items()},8);assert v>B**8;return (len(str(v))-1)//8

def ancestor(m,z,j,mode,head):
 old=PA.SM
 try:PA.SM=(*SM,z);r=PA.ancestry('2,30',mode,m|(j<<4),head=head);assert r[0]!='open';return r
 finally:PA.SM=old

def nonlast():
 sys.set_int_max_str_digits(0);out={};ds=json.loads((HERE/'SC230Dual.json').read_bytes());hy=json.loads((HERE/'S230Hyper.json').read_bytes())
 for m in range(16):
  if m in (0,6):out[str(m)]=['dual',fromdual(m,ds[str(m)][1])]
  elif m in (2,8):
   old=DM.SM
   try:
    DM.SM=(*SM,31);out[str(m)]=['dual31',*[fromdual(m|(j<<4),hy[str(m)]['31'][j][2]) for j in (0,1)]]
   finally:DM.SM=old
  elif m in (1,5):out[str(m)]=['anc31',*[ancestor(m,31,j,'spec23',96 if m==1 else 64) for j in (0,1)]]
  elif m!=9:
   r=unres(m);assert r[0]!='open';out[str(m)]=r
 return out
if __name__=='__main__':
 assert __debug__;r=nonlast();print('verified masks',len(r),r);(HERE/'Last15.json').write_text(json.dumps(r))
