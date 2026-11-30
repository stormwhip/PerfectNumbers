"""Try stronger donor and explicit true support on f4 middles. Failed categories are listed; only all-categories pass earns a whole row."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
if __name__=='__main__':
 assert __debug__;configure('NextBank.json','NextChains.json');f=int(sys.argv[1]);
 for k in map(int,sys.argv[2:]):print('SPLUS',f,k,S.run(f,k,(3,5,11,13,17)),flush=True)
