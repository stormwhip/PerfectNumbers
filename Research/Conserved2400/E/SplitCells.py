"""Three surviving Q rows, support subpartitions of remaining R on 7:34 / f24 only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Union import scope,child_domain,T,Q,FACT
from Support import run
if __name__=='__main__':
 assert __debug__;f=24;h=int(sys.argv[1]);q=Q[4];r=Q[24];FACT[24]=sorted(set(FACT[24]+FACT[4]));oo=child_domain([(7,34),(T,f)],(19,),q)[0];vv=child_domain(oo[str(h)],(19,),r)[0]
 for k in map(int,sys.argv[2:]):
  print('SPLIT',h,k,run(f,k,(3,5,11,13,17),rows=vv[str(k)]),flush=True)
