"""A disjoint alternative SECOND-coordinate partition for f=24; do not add to Slim(24)."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Slim import run
from Leaf import FACT,sig,strip,T,prime
Q=369182413416614361459515514121
if __name__=='__main__':
 assert __debug__ and sig(T,24)%sig(T,4)==0 and sig(T,4)==5*19235220987001*Q and prime(Q)
 FACT[24]=[5,101,19235220987001,Q];run(24,q_override=Q)
