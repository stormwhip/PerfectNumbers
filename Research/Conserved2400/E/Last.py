"""A complete f=24, Q=10 row if the last R=18 is defeated using exact support cases."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from Support import *
if __name__=='__main__':
 import Support
 orig=Support.child_domain
 h,k=map(int,sys.argv[1:3]);FACT[24]=sorted(set(FACT[24]+FACT[4]));P=orig([(7,34),(T,24)],(19,),Q[4])[0][str(h)];pk=orig(P,(19,),Q[24])[0][str(k)]
 assert Support.run(24,k,tuple(map(int,sys.argv[3:])) or (3,5,11,13),rows=pk)
