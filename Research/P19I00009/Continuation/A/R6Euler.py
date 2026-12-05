"""Third owner forced in the remaining e4 Euler child."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6Lower import *
from R6Owners import P4,P41

def check():
 r,s,ax=setup();reg=augment(O.owner_registry());O.owner_registry=lambda:reg;r.update({P:4,P4:1});s=s+[P,4,P4,1];assert R.C.sigma(P,4)==P4 and R.C.sigma(P4,1)==2*830549*2638567*P41
 ax=exact_split(r,P41,E.split(r,P41));leaves=[try_leaf({**r,P41:j},s+[P41,j],(*H,*EX)) for j in ax['spectrum']];return dict(scope=s,split=ax,leaves=leaves,closed=all(v['closed'] for v in leaves))
if __name__=='__main__':print(json.dumps(check()))
