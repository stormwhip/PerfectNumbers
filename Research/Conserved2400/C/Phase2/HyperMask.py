"""True finite extra support split on one further inexpensive prime inside the sole unresolved small mask. Permit a different calibrated integer output share per branch, validated separately."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from DualOptimize import *

def trial(n,mode,mask,z,head=32,k=8):
 # Model supports extra presence bits by overriding SM only in its defining module, local process only. Root lower bound includes all forced/present rows of this genuine branch.
 import DualOptimize as D
 old=D.SM;D.SM=(*SM,z);out=[]
 try:
  for v in [0,1]:
   mm=mask|(v<<4);m=Model(n,mode,mm,head=head);x,w=m.optimize(k,96);print(n,z,v,(len(str(x))-1)//k,x>B**k,flush=True);out.append([(len(str(x))-1)//k,x>B**k,w])
 finally:D.SM=old
 return out
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=sys.argv[1];out={}
 for n in sys.argv[2:]:
  out[n]={}
  for z in [7,31,37,61,67,73,109,17,23]:
   if z in (7,19):continue
   r=trial(n,mode,9,z);out[n][z]=r;(HERE/'HyperMask.json').write_text(json.dumps(out))
   if all(x[1] for x in r):break
