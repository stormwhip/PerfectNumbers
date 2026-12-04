"""Grow the common hint table at actual minimizing witnesses (discovery only)."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));import Discover as D
sys.path.insert(0,str(Path(__file__).resolve().parent));import Engine as X
from collections import Counter
seen=Counter()
for b,ps in X.PREF.items():
 for i,j in ps:
  f=X.forest(b,((X.A,i),(X.Y,j)),True)
  if f:
   v,z=f.lower()
   if v<=X.B:
    for q,e,c in f.witness(z):
     if c>1 and f'{q} {e}' not in D.book['hints'] and (q**e).bit_length()<4500:seen[q,e]+=1
print('tasks',len(seen),flush=True)
for idx,((q,e),freq) in enumerate(seen.most_common()):
 D.fac(q,e)
 if idx%10==0:D.save();print(idx,q,e,freq,flush=True)
D.save()
