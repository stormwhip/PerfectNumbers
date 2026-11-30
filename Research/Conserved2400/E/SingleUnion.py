"""Two donor graphs on singleton j6: old Q42-tail frozen graph plus f52 graph. Names are unioned but we choose a single parent per child, validating fresh local state and primality."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
from Seven12 import prefix
from Leaf import sig
from fractions import Fraction

def run(h):
 P=prefix(42,6,0)+[(3,h)];s0=A.C.State(P);I=Fraction(A.prod(sig(p,e) for p,e in P),s0.X);tail=json.loads(gzip.decompress((H.parents[1]/'UnifiedEvening2400/B/Tail7-6.json.gz').read_bytes()));tr=next(a['tree'] for a in A.old['records'] if a['f']==52);candidate=set(A.SMALL)|set(tail['roots'])|set(tr['roots'])|{q for q,z in tail['edges']+tr['owners']};K={p for p in candidate if not s0.D%p};ck=A.cache(A.Recheck(A.old['ecpp']|tail['ecpp']|json.loads((H/'NextChains.json').read_bytes()),A.old['pocklington']).prime);assert all(ck(p) for p in K)
 def ab(ps):
  v=I*A.prod(Fraction(sig(p,2),p*p) for p in ps);return v>2 and all(v*Fraction(p*(p+1),sig(p,2))>2 for p in ps if p%4==1)
 if ab(K):return 'abundance'
 bans={p for p in A.SMALL[:35] if p not in K|set(s0.rows)|{19} and ab(K|{p})};s=A.C.State(P,absent=tuple(sorted(bans)));assert not s.conflict;rt=sorted(K);free=candidate-set(s.rows)-set(s.bad)
 for ix,edges in enumerate([tail['edges']+tr['owners'],tr['owners']+tail['edges']]):
  seen=set(rt);kids={};ed=[];fr=rt.copy()
  for q,z in edges:kids.setdefault(z,[]).append(q)
  for p in fr:
   for q in kids.get(p,[]):
    if q in free and q not in seen:ed.append((q,p));seen.add(q);fr.append(q)
  head=192;A.C.validate_forest(s,rt,ed,head,ck);a=A.C.Forest(s,rt,ed,head).lower()[0];
  if a>A.B:
   b=A.exact_absence_bound(P,rt,ed,head,s.bad,A.B);assert b>A.B;return [ix,len(str(min(a,b)))-1]
 return None
if __name__=='__main__':
 from SingleVerify import verify
 assert __debug__;configure('NextBank.json','NextChains.json');hs=set(verify()[6])-{int(p.stem.split('-')[-1]) for p in H.glob('Growth-712-*.json')}
 for h in sorted(hs):print('UNIONJ',h,run(h),flush=True)
