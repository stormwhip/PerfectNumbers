"""H=5, v3=2, Euler=5: show at least one mandatory unlisted ordinary high, and enumerate remaining finite target cases."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from SlotFive import *
from Stripped import possible
# All small bases and forced children have spent no odd negative support. Thus one of the three high bases is outside U; its own factor <=(T+1)/T.
# Reuse H4 table with that safe multiplicative penalty on all caps; no further target of a small square appears.
def main():
 assert all(possible(p,0)==1 for p in U) and possible(5,1)==1
 mod=sys.modules['SlotFive'];orig=mod.bas;mod.bas*=F(T+1,T)
 pair=dict(run());mod.bas=orig
 for b,L in pair.items():
  print('b',b,'sizes',len(L),'both generic?',(0,0) in L,'r=generic y',[y for r,y in L if not r]); assert (0,0) not in L
 print('one unlisted high mandatory; additional pair classified')
if __name__=='__main__':main()
