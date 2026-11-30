"""Integer tail on true v5(N), both roles at s=856. No dependence on any finite forest hints."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from FiveScan import *
if __name__=='__main__':
 assert nosource(5) and 41**(5**5-1)>B
 for mode,D in [(0,364),(1,550)]:
  # For d>=D, count only D promised units; u=min(D,v5(q+1)) and price at least 5^D. D symbolic, do not use any divisor of sigma(5^D).
  v=5**D*fivebase(D,mode);assert v>B; print(mode,D,len(str(v))-1)
