"""Endpoint positive-five exact ledger: do not trust discovery rows or add exclusions from independent complete-completion bounds multiplicatively."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveAtoms import *
from FiveDirect import run as direct
INNER=[6,10,12,16,22,28,30,40,42,46,70,72,82,90,96,138,148,166,172,180,418,420]
OUTER=[6,10,12,16,18,22,28,30,36,40,42,46,48,52,58,60,66,70,72,76,78,82,88,90,96,100,102,106,108,112,118,120,126,130,132,136,138,142,148,150,172,192]
if __name__=='__main__':
 assert __debug__;full_domain();from itertools import chain
 for mode,D,named in [(1,550,INNER),(0,364,OUTER)]:
  assert 5**D*fivebase(D,mode)>B
  for d in range(2,D,2):
   if d in named or gcd((5**(d+1)-1)//4,3*bad)>1:continue
   if ebonus(d,mode)*fivebase(d,mode)>B:continue
   assert mode and direct(d)[0]>2400,d
  print('PASS necessary positive-five list',mode,len(named),named,flush=True)
