"""Single Q42 exact cube: local forced support plus branch-specific frozen graph. Exact true output refines the old tail; no monotonic transfer of exact exponents."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Tail import *
from Single42 import certificate
from VerifyForest import exact_state

def run(j,h):
 P=prefix(42,j,0)+[(3,h)];assert exact_state(P,(19,))[0];s0=C.State(P);K={q for q in SMALL if not s0.D%q};fixed=set(s0.rows);assert all(prime(p) for p in K);I=Fraction(prod(sig(p,e) for p,e in P),s0.X)
 def ab(ps):
  v=I*prod(Fraction(sig(p,2),p*p) for p in ps);return v>2 and all(v*Fraction(p*(p+1),sig(p,2))>2 for p in ps if p%4==1)
 if ab(K):return 'abundance'
 banned={p for p in SMALL[:35] if p not in K|fixed|{19} and ab(K|{p})};s=C.State(P,absent=tuple(sorted(banned)));assert not s.conflict;ds=json.loads(gzip.decompress((H/f'Tail7-{j}.json.gz').read_bytes()));V=set(ds['roots'])|{q for q,z in ds['edges']};free=(V|K)-set(s.rows)-set(s.bad);rt=sorted(p for p in free if s.D%p==0);used=set(rt);kids={};ed=[];fr=rt.copy()
 for q,z in ds['edges']:kids.setdefault(z,[]).append(q)
 while fr:
  z=fr.pop()
  for p in kids.get(z,[]):
   if p in free and p not in used:ed.append((p,z));used.add(p);fr.append(p)
 hd=ds['head'];ck=cache(Recheck(ds['ecpp'],{}).prime);C.validate_forest(s,rt,ed,hd,ck);a=C.Forest(s,rt,ed,hd).lower()[0];b=exact_absence_bound(P,rt,ed,hd,s.bad,B) if a>B else a;return len(str(min(a,b)))-1 if min(a,b)>B else None
if __name__=='__main__':
 assert __debug__;j=int(sys.argv[1]);rng=map(int,sys.argv[2:]) if len(sys.argv)>2 else range({2:828,6:170,10:698}[j],0,-2)
 for h in rng:
  if (j==6 and (h<8 or h in (14,20,26,32,34,44,46,48,54))) or (j==2 and h==4):continue
  P=prefix(42,j,0)+[(3,h)]
  if not certificate(P):print('TREE',j,h,run(j,h),flush=True)
