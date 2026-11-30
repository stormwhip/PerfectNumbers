"""Target the actual Q=1,6 remainders after stronger whole-Q=4 elimination. Emit standalone winner records."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
if __name__=='__main__':
 assert __debug__;configure()
 for h,arg in [(1,[4,12,16,18,22,28,30]),(6,[4,18,22])]:
  for k in arg:
   w=run(h,k);print('ROUND',h,k,'direct',w,flush=True)
   if w is None:print('ROUND',h,k,'support',run(h,k,True),flush=True)
