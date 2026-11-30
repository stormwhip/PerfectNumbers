"""True singleton shard alternative: transfer bank on old eight v_L subrows of f12."""
import sys,gzip,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Probe import *
from fractions import Fraction
from Leaf import sig
from Seven12 import prefix,extra_absences
from VerifyForest import val
H=Path(__file__).resolve().parents[2]/'UnifiedEvening2400/B'
if __name__=='__main__':
 assert __debug__;trees=[(52,next(a['tree'] for a in old['records'] if a['f']==52),{},old['pocklington'])];
 for kk in [126,106,36,18,100,88,72]:
  data=json.loads(gzip.decompress((H/f'Seven-12-2-{kk}.json.gz').read_bytes()));trees.append((kk,{'roots':data['roots'],'owners':data['edges'],'head':data['head']},data['ecpp'],{}))
 for k in list(map(int,sys.argv[1:])) or [78,66,28,20,12,8,6,2]:
  pk=prefix(12,2,k);vv=C.State(pk);K={p for p in SMALL if not vv.D%p};full=Fraction(prod(sig(p,e) for p,e in pk),vv.X);full*=prod(Fraction(sig(p,2),p*p) for p in K);disc=lambda K:min([Fraction(1)]+[Fraction(p*(p+1),sig(p,2)) for p in K if p%4==1]);
  if full*disc(K)>2:print('ABUNDANCE',k,flush=True);continue
  bad=set(extra_absences(pk))|{p for p in SMALL[:25] if p not in K|set(vv.rows)|{19} and full*Fraction(sig(p,2),p*p)*disc(K|{p})>2};s=C.State(pk,absent=tuple(bad));assert not s.conflict
  for name,t,ec,pc in trees:
   ck=cache(Recheck(old['ecpp']|ec,pc).prime);V=set(t['roots'])|{q for q,z in t['owners']};free=(V|K)-set(s.rows)-set(s.bad);rt=sorted(p for p in free if s.D%p==0);used=set(rt);kids={};ed=[];fr=rt.copy()
   for q,z in t['owners']:kids.setdefault(z,[]).append(q)
   while fr:
    p=fr.pop()
    for q in kids.get(p,[]):
     if q not in used and q in free:ed.append((q,p));used.add(q);fr.append(q)
   hd=max(96,t['head']);C.validate_forest(s,rt,ed,hd,ck);a=C.Forest(s,rt,ed,hd).lower()[0];print('TEST',k,name,len(str(a))-1,flush=True)
   if a>B:
    b=exact_absence_bound(pk,rt,ed,hd,s.bad,B);assert b>B;print('WIN',k,name,len(str(b))-1,flush=True);break
