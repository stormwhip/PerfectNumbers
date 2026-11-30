"""Strengthen existing upward tails under additional absences derived uniformly from v3>=a."""
from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path(__file__).parent));from Probe import *
from Seven12 import prefix
from Full48Eight import independently
from fractions import Fraction
from Leaf import sig
H=Path(__file__).resolve().parents[2]/'UnifiedEvening2400/B'
def test(j,a,verbose=True):
 P=prefix(42,j,0);base=C.State(P);K={p for p in SMALL if p not in base.rows and not base.D%p}-{3};assert all(prime(p) for p in K);I=Fraction(prod(sig(p,e) for p,e in P),base.X)*Fraction(sig(3,a),3**a)
 def ab(ps):
  w=I*prod(Fraction(sig(p,2),p*p) for p in ps);return w>2 and all(w*Fraction(p*(p+1),sig(p,2))>2 for p in ps if p%4==1)
 ban={p for p in SMALL[:35] if p not in K|set(base.rows)|{3,19} and ab(K|{p})};s=C.State(P,absent=tuple(sorted(ban)),present=[3],lo={3:a});assert not s.conflict and 5 in ban;don=json.loads(gzip.decompress((H/f'Tail7-{j}.json.gz').read_bytes()));t={'roots':don['roots'],'owners':don['edges']};V=set(t['roots'])|{q for q,z in t['owners']};free=(V|K|{3})-set(s.rows)-set(s.bad);rt=sorted({3}|{p for p in free if s.D%p==0});used=set(rt);kids={};ed=[];fr=rt.copy()
 for q,z in t['owners']:kids.setdefault(z,[]).append(q)
 while fr:
  p=fr.pop()
  for q in kids.get(p,[]):
   if q not in used and q in free:ed.append((q,p));used.add(q);fr.append(q)
 hd=don['head'];ck=cache(Recheck(don['ecpp'],{}).prime);C.validate_forest(s,rt,ed,hd,ck);w=C.Forest(s,rt,ed,hd).lower()[0];b=independently(P,s.bad,rt,ed,hd,(3,),{3:a}) if w>B else w
 if verbose:print('TAIL',j,a,sorted(ban),len(str(min(w,b)))-1,min(w,b)>B,flush=True)
 return min(w,b)>B
if __name__=='__main__':
 assert __debug__
 for j in map(int,sys.argv[1:]):
  l=0;u={2:415,6:86,10:350}[j]
  assert test(j,2*u)
  while u-l>1:
   m=(l+u)//2
   if test(j,2*m):u=m
   else:l=m
  print('COVER',j,2*u,flush=True)
