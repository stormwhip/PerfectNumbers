"""One more bounded search, stronger discovered factors; proof replay needs only exact divisibility and deterministic primality of the short auxiliary label list."""
from pathlib import Path
from math import gcd,prod,isqrt
import sys,json,time
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import Root31Leaves as A;import Root31Upgrade as E
from Root31Arithmetic import hs,prime,B,HIST
from Root31Subrows import rough,candidates
from Root31Forest import Index,W

def check(tree,P,row):return A.audit(P,row,tree)
def run(search):
 t0=time.time();orig=A.factors;pref=['Leaves','Upgrade','Rich'];sk=[json.loads((HERE/f'Root31{f}.json').read_bytes()) for f in pref];fp=HERE/'Root31Deep.json';fq=HERE/'Root31DeepLabels.json'
 if search:
  # union of all saved old small labels for these twelve fibers, only as trial divisors (all must pass deterministic MR64 at admission).
  tall=set()
  for file in W.glob('Best*.json'):
   row=json.loads(file.read_bytes());tall.update(q for q,p in row['owners'] if q<2**64);tall.update(row['roots'])
  tall={q for q in tall if q<2**64 and prime(q)};index=Index(tall);dat={};qs={}
 else:dat=json.loads(fp.read_bytes());qs=json.loads(fq.read_bytes());assert all(all(prime(q) for q in l) for l in qs.values())
 for h in hs:
  if h in (172,280):continue
  extra=set();tab={};p=max(rough(h)[2]);xs=candidates(h)[0]
  if not search:index=Index(set(qs[str(h)])) if qs[str(h)] else None;assert set(map(int,dat[str(h)]))<={e for e,L,D in xs}
  for e,L,D in xs:
   k=str(e)
   if any(k in x[str(h)] for x in sk):continue
   if not search and k not in dat[str(h)]:continue
   if search and (len(str(L))<1420 or h==192 and len(str(L))<1850):continue
   witness=set()
   @cache
   def full(y):
    base,n=orig(y);v=set(base)
    if index:
     for r in index.factors(n):
      assert y%r==0;v.add(r);witness.add(r)
    return tuple(sorted(v)),1
   A.factors=full;E.decide.cache_clear();P=((31,2),(331,h),(p,e));row=A.classify(P)
   if not search:check(dat[str(h)][k],P,row);continue
   if row is None:tree=1
   else:
    tree=E.find(P,row,14,[1600])
   if tree:tab[k]=tree;extra.update(witness);print('new',h,e,flush=True)
  if search:dat[str(h)]=tab;qs[str(h)]=sorted(extra)
  print('finished',h,len(dat[str(h)]),time.time()-t0,flush=True);A.factors=orig
 if search:fp.write_text(json.dumps(dat,separators=(',',':'))+'\n',encoding='utf8');fq.write_text(json.dumps(qs,separators=(',',':'))+'\n',encoding='utf8')
 print('total',sum(map(len,dat.values())),flush=True)
if __name__=='__main__':assert __debug__;run('--save' in sys.argv)
