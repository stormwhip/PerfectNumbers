"""Joint exact column and outgoing lower bound on a finite selected family: surcharge a common CRT/valuation multiplier only if every possible pattern fits. All-active lower gap if true support survives. See ReturnFlow."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from DualOptimize import *

def relaxed(n,mode,mask,zlist):
 # Independently valid dual: for each actual row cut using unequal integer incoming weights. Optimized via coordinate-ascent followed by supporting hyperplane min. Final proof uses exact Model.solve only, not optimization.
 k=16;M=Model(n,mode,mask,head=80);w={};s,_=M.solve(w,k)
 for z in zlist:
  if z not in M.labels:continue
  mx=s;cw=None
  for a in (2,4,6,8,10,12,14):
   y=dict(w);y[z]=a;x,_=M.solve(y,k)
   if x>mx:mx=x;cw=y
  if cw is not None:w=cw;s=mx
 return s,w
