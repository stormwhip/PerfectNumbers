"""Further singleton j6 exclusions on its remaining twenty true h values only, exact forced R=3 cyclotomic labels with certified ECPP, no FactorDB in replay."""
from pathlib import Path
import sys,json,gzip
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
from Seven12 import prefix
from fractions import Fraction
from Leaf import sig

def calc(h):
 P=prefix(42,6,0)+[(3,h)];s0=A.C.State(P);td=json.loads(gzip.decompress((H.parents[1]/'UnifiedEvening2400/B/Tail7-6.json.gz').read_bytes()));op=json.loads((H/'Small3Bank.json').read_bytes());K={p for fs in op.values() for p in fs}|set(td['roots'])|set(A.SMALL);K={p for p in K if not s0.D%p};cc=A.cache(A.Recheck(td['ecpp']|json.loads((H/'Small3Chains.json').read_bytes())|json.loads((H/'NextChains.json').read_bytes())|A.old['ecpp'],A.old['pocklington']).prime);assert all(cc(p) for p in K);I=Fraction(A.prod(sig(p,e) for p,e in P),s0.X)
 def ab(ps):
  d=I*A.prod(Fraction(sig(p,2),p*p) for p in ps);return d>2 and all(d*Fraction(p*(p+1),sig(p,2))>2 for p in ps if p%4==1)
 if ab(K):return 'abundance'
 bad={p for p in A.SMALL[:35] if p not in K|set(s0.rows)|{19} and ab(K|{p})};s=A.C.State(P,absent=tuple(sorted(bad)));assert not s.conflict;V=set(td['roots'])|{q for q,z in td['edges']};free=(V|K)-set(s.rows)-set(s.bad);rt=sorted(q for q in free if not s.D%q);used=set(rt);ed=[];kids={};fr=rt.copy()
 for q,z in td['edges']:kids.setdefault(z,[]).append(q)
 while fr:
  z=fr.pop()
  for p in kids.get(z,[]):
   if p in free and p not in used:used.add(p);ed.append((p,z));fr.append(p)
 hd=192;A.C.validate_forest(s,rt,ed,hd,cc);a=A.C.Forest(s,rt,ed,hd).lower()[0];b=A.exact_absence_bound(P,rt,ed,hd,s.bad,A.B) if a>A.B else a;return len(str(min(a,b)))-1 if min(a,b)>A.B else None
if __name__=='__main__':
 assert __debug__;configure('NextBank.json','NextChains.json')
 for h in map(int,sys.argv[1:]):print('NEXT3',h,calc(h),flush=True)
