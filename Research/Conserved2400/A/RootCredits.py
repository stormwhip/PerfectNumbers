"""Useful certified marginal profiles; do not add columns without a disjoint-share proof."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from ColorForest import calc,run,P

def digits(x):
 i=0
 while x>=10**(i+1):i+=1
 return i
if __name__=='__main__':
 raw=run(160,detail=True);rows={p:list(map(digits,vs)) for p,vs in raw.items()}
 for k,w in [(8,7),(3,2),(4,3),(5,4),(7,6),(9,8)]:
  d=calc(k,w,True)
  for p,v in d.items():rows[p].append(digits(v))
  (P/'RootCredits.json').write_text(json.dumps(rows));print('added',k,w,flush=True)
