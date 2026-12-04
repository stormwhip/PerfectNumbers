"""Optional finishing growth: certify all named primes, then grow actual mixed minimizers."""
from concurrent.futures import ThreadPoolExecutor
import sys, json, importlib, math
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Discover as D,Solve as S
pool=ThreadPoolExecutor(max_workers=16)
if __name__=='__main__':
 hs,old,j=S.snapshot();available=set(c for row in D.memo.values() for c in row);need=sorted(available-set(old));list(pool.map(D.proof,need));D.save();S.snapshot.cache_clear();print('missing',len(need),'after',len(available-set(S.snapshot()[1])),flush=True)
 for it in range(60):
  todo=set();scores=[]
  for e in (2,4,6,10,12):
   for ban in (57,95):
    v,st=S.price(S.setup(((S.T,e),),ban),ban,35);scores.append((e,ban,round(math.log10(v),1)))
    if v>S.B or st is None:continue
    mf,roots=st
    def visit(z):
     k,cs=mf(z)[1];todo.add((z,k));[visit(c) for c in cs]
    for z in roots:visit(z)
  todo=[(z,e) for z,e in todo if f'{z} {e}' not in D.attempt];print(it,len(todo),scores,flush=True)
  if not todo:break
  list(pool.map(D.enrich,todo));D.save();S.snapshot.cache_clear()
