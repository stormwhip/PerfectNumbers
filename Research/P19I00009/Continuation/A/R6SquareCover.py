"""Deterministic exact square tree. Unclosed nodes stay explicit, never credited."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6SquareBank import *
DIR=Path(__file__).resolve().parent
PATHS={():J,(2,):A,(4,):F.Z,(6,):D.B,(8,):U,(12,):197429797,(2,2):B,(2,4):14315934076978921,(2,6):S,(2,2,2):C,(4,2):D.Z4,(6,2):D.Z6}

def check(selected=None):
 r,s,ax=setup();assert 2 in ax['open'];r[F.P]=2;s=s+[F.P,2]
 def walk(w,t,path):
  q=PATHS.get(path)
  if q is None:
   p,h=t[-2:];return dict(scope=t,closed=True,why='forced_5') if F.R.C.sigma(p,h)%5==0 else F.try_leaf(w,t,F.H2)
  ax=F.exact_split(w,q,F.E.split(w,q));kids=[]
  for h in ax['spectrum']:
   if not path and selected and h not in selected:continue
   v=walk({**w,q:h},t+[q,h],path+(h,));kids.append(v);print(path+(h,),v['closed'],file=sys.stderr,flush=True)
  return dict(scope=t,split=ax,leaves=kids,closed=len(kids)==len(ax['spectrum']) and all(v['closed'] for v in kids))
 return walk(r,s,())
if __name__=='__main__':print(json.dumps(check(set(map(int,sys.argv[1:])))))
