"""Search using certified Ochem/old-tree factor labels of large outputs; replay only arithmetic labels <2^64, independent of factor provenance."""
from pathlib import Path
import sys,json,time
from functools import cache
from math import gcd,prod,isqrt
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import Root31Leaves as A;import Root31Upgrade as E
from Root31Arithmetic import hs,prime,S,B,RT,HIST
from Root31Subrows import rough,candidates
from Root31Forest import Index,W
from Root31Leaves import audit
class Aux:
 def __init__(self,h):
  self.h=h;self.extra=RootBank[h];self.ix=Index(self.extra) if self.extra else None;self.labels=set();self.raw=A.factors
 @cache
 def get(self,y):
  p,n=self.raw(y);out=set(p)
  if self.ix:
   for r in self.ix.factors(n):
    assert prime(r) and y%r==0;out.add(r);self.labels.add(r)
  return tuple(sorted(out)),1

def treevalues(t):
 if t==1:return set()
 p,ch=t;r={p}
 for e,ct in ch:r|=treevalues(ct)
 return r

def run(search):
 global RootBank
 files=[HERE/'Root31Rich.json',HERE/'Root31RichLabels.json'];x,z=files
 if search:
  RootBank={h:{q for q,p in json.loads((W/f'Best{172 if h==192 else h}.json').read_bytes())['owners'] if 3<=q<2**64} for h in hs};res={};labels={}
 else:res=json.loads(x.read_bytes());labels=json.loads(z.read_bytes());RootBank={int(h):set(q) for h,q in labels.items()};assert all(all(prime(q) for q in qs) for qs in RootBank.values())
 skip=json.loads((HERE/'Root31Leaves.json').read_bytes());sk2=json.loads((HERE/'Root31Upgrade.json').read_bytes());orig=A.factors;t0=time.time();win=0
 for h in hs:
  if h in (172,280):continue
  b=Aux(h);A.factors=b.get;E.decide.cache_clear();tab={};p=max(rough(h)[2]);lst=candidates(h)[0]
  if not search:assert set(map(int,res[str(h)]))<={e for e,L,D in lst}
  for e,L,D in lst:
   j=str(e)
   if j in skip[str(h)] or j in sk2[str(h)]:continue
   P=((31,2),(331,h),(p,e))
   if not search:
    if j in res[str(h)]:A.audit(P,A.classify(P),res[str(h)][j]);win+=1
    continue
   row=E.decide(P)
   # Ignore if already disproved by the independent prior certificates. Current stronger prime factor set can imply a direct proof even at a smaller prefix.
   if row is None:ans=1
   else:
    digs=len(str(row[-1]))-1
    if h==192 and digs<2080 or digs<1650:continue
    ans=E.find(P,row,8,[170]);E.decide.cache_clear()
   if ans:tab[j]=ans;win+=1;print('extra',h,e,flush=True)
  if search:res[str(h)]=tab;labels[str(h)]=sorted(b.labels)
  A.factors=orig;print('h',h,'n',len(tab) if search else len(res[str(h)]),time.time()-t0,flush=True)
 if search:x.write_text(json.dumps(res,separators=(',',':'))+'\n',encoding='utf8');z.write_text(json.dumps(labels,separators=(',',':'))+'\n',encoding='utf8')
 print('rich',win,flush=True)
if __name__=='__main__':assert __debug__;run('--save' in sys.argv)
