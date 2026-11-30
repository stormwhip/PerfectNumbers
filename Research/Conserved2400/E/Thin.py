"""Compact direct f24 first proof: authenticates direct R-independent large Q rows and all historical + new R=1 axis siblings using strongest certified roots, no imported local estimates."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
if __name__=='__main__':
 assert __debug__;configure();q=A.Q[4];opts,t=A.child_domain([(7,34),(A.T,24)],(19,),q);assert len(opts)==20 and t==63
 for k,pk in opts.items():print('THIN',k,A.calc(24,int(k),pk),flush=True)
