"""Authentication of extra exact singleton (7,12)/Q42/j6 detections. No discovery or sympy dependencies."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
from Single42 import sig,prod,Fraction
from Seven12 import prefix
from SingleVerify import verify as baseline

def check(h):
 p=H/f'Growth-712-{h}.json';d=json.loads(p.read_bytes());assert d['f']==712 and d['k']==h;P=prefix(42,6,0)+[(3,h)];s0=A.C.State(P);K={p for p in A.SMALL if not s0.D%p};assert all(A.check(p) for p in K);I=Fraction(prod(sig(p,e) for p,e in P),s0.X)
 def ab(ps):
  v=I*prod(Fraction(sig(p,2),p*p) for p in ps);return v>2 and all(v*Fraction(p*(p+1),sig(p,2))>2 for p in ps if p%4==1)
 bans={p for p in A.SMALL[:35] if p not in K|set(s0.rows)|{19} and ab(K|{p})};s=A.C.State(P,absent=tuple(sorted(bans)));assert not s.conflict;don=json.loads(gzip.decompress((H.parents[1]/'UnifiedEvening2400/B/Tail7-6.json.gz').read_bytes()));V=set(don['roots'])|{q for q,z in don['edges']};free=(V|K)-set(s.rows)-set(s.bad);rt=sorted(p for p in free if not s.D%p);used=set(rt);kids={};ed=[];fr=rt.copy()
 for q,z in don['edges']:kids.setdefault(z,[]).append(q)
 while fr:
  z=fr.pop()
  for p in kids.get(z,[]):
   if p in free and p not in used:ed.append((p,z));used.add(p);fr.append(p)
 hd=d['head'];ed+=d['extra'];ck=A.cache(A.Recheck(A.old['ecpp']|don['ecpp']|json.loads((H/'NextChains.json').read_bytes())|d['ecpp'],A.old['pocklington']).prime);A.C.validate_forest(s,rt,ed,hd,ck);a=A.C.Forest(s,rt,ed,hd).lower()[0];b=A.exact_absence_bound(P,rt,ed,hd,s.bad,A.B);assert min(a,b)>A.B;print('PASS j6 v3',h,len(str(a))-1,len(str(b))-1,flush=True)
if __name__=='__main__':
 assert __debug__;configure('NextBank.json','NextChains.json');hs=list(map(int,sys.argv[1:])) if len(sys.argv)>1 else sorted(int(p.stem.split('-')[-1]) for p in H.glob('Growth-712-*.json'));orig=baseline()[6];assert set(hs)<=set(orig)
 for h in hs:check(h)
 print('RESIDUAL j6',sorted(set(orig)-set(hs)),flush=True)
