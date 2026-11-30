"""At f=24 choose Q=Phi_5(T)'s largest prime, not the historical R axis."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from AllHeads import *
if __name__=='__main__':
 assert __debug__;q=Q[4];assert prime(q) and sig(T,24)%q==0;FACT[24]=sorted(set(FACT[24]+FACT[4]));opts,tail=child_domain([(7,34),(T,24)],(19,),q);assert tail==63;ks=sorted(set(map(int,opts))-{21,22,24,25,28,29,30},reverse=True)
 for k in ks:print('AXIS',k,calc(24,k,opts[str(k)]),flush=True)
