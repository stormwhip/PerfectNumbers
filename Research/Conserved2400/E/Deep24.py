"""On the 3 surviving Q-family rows, split R cells on exact next compulsory A=19235220987001. Strong donor across current whole prefix."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from FourGrid import *
if __name__=='__main__':
 assert __debug__;Q4=Q[4];R=Q[24];A=19235220987001;assert prime(A) and sig(T,24)%A==0;FACT[24]=sorted(set(FACT[4]+FACT[24]));h,k=map(int,sys.argv[1:3]);qrows=child_domain([(7,34),(T,24)],(19,),Q4)[0][str(h)];pk=child_domain(qrows,(19,),R)[0][str(k)];opts,tail=child_domain(pk,(19,),A);print('PART',h,k,list(opts),tail,flush=True)
 for j in sorted(map(int,opts),reverse=True):print('DEEP',h,k,j,calc(24,k,opts[str(j)]),flush=True)
