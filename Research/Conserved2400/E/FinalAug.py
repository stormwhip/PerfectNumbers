"""Two ECM factors shared by every f22 row, proved by deterministic 64-bit test with exact cyclotomic divisibility. No change to older banks."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
EX=[604607129593,2672311965988646381]
def add():
 assert all(A.prime(p) for p in EX) and A.sig(A.T,22)%A.prod(EX)==0
 for m in (A,M,S):m.SMALL=list(m.SMALL)+EX
if __name__=='__main__':
 assert __debug__;configure('NextBank.json','NextChains.json');add();op=A.child_domain([(7,34),(A.T,22)],(19,),A.Q[22])[0]
 for k in map(int,sys.argv[1:]):print('AUG',22,k,A.calc(22,k,op[str(k)]),flush=True)
