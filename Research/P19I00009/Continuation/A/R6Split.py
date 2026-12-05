"""Exact conditional two-axis split for selected remaining children."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6Lower import *
from R6Owners import P4,P8,P10

def split_check(e):
 r,s,ax=setup();reg=augment(O.owner_registry());O.owner_registry=lambda:reg;assert e in ax['open'];r[P]=e;s=s+[P,e]
 q={4:P4,8:P8,10:P10,14:P4,2:6125090467,6:1186014250613182621,12:6944321637347251}[e];xs=exact_split(r,q,E.split(r,q));leaves=[]
 for j in xs['spectrum']:
  t=s+[q,j];w={**r,q:j};v=dict(scope=t,closed=True,why='forced_5') if R.C.sigma(q,j)%5==0 else try_leaf(w,t,(*H,*EX));leaves.append(v);print('tested',e,j,v['closed'],file=sys.stderr,flush=True)
 return dict(scope=s,split=xs,leaves=leaves,closed=all(x['closed'] for x in leaves))
if __name__=='__main__':print(json.dumps(split_check(int(sys.argv[1]))))
