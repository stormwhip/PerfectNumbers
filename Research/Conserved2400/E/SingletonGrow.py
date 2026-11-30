"""Grow on the exact (7,12,Q42,173^6,3^h) positive singleton branch using its own registered tail donor."""
from pathlib import Path
import sys,json,gzip
sys.path.insert(0,str(Path(__file__).parent));import Grow as g
from Single42 import sig,prime,prod,Fraction
from Seven12 import prefix

def setup(h):
 P=prefix(42,6,0)+[(3,h)];s0=g.A.C.State(P);K={p for p in g.A.SMALL if not s0.D%p};I=Fraction(prod(sig(p,e) for p,e in P),s0.X)
 def ab(ps):
  v=I*prod(Fraction(sig(p,2),p*p) for p in ps);return v>2 and all(v*Fraction(p*(p+1),sig(p,2))>2 for p in ps if p%4==1)
 bans={p for p in g.A.SMALL[:35] if p not in K|set(s0.rows)|{19} and ab(K|{p})};s=g.A.C.State(P,absent=tuple(sorted(bans)));d=json.loads(gzip.decompress((g.H.parents[1]/'UnifiedEvening2400/B/Tail7-6.json.gz').read_bytes()));V=set(d['roots'])|{q for q,z in d['edges']};free=(V|K)-set(s.rows)-set(s.bad);rt=sorted(q for q in free if not s.D%q);used=set(rt);kids={};ed=[];fr=rt.copy()
 for q,z in d['edges']:kids.setdefault(z,[]).append(q)
 while fr:
  z=fr.pop()
  for q in kids.get(z,[]):
   if q in free and q not in used:ed.append((q,z));used.add(q);fr.append(q)
 return P,s,rt,ed
if __name__=='__main__':
 h=int(sys.argv[1]);g.prep=lambda f,k,ex=None:setup(k);g.main(712,h)
