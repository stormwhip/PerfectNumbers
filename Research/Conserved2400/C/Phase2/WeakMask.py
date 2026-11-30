"""Select only divisors of rows actually minimizing the strongest real-mask ancestor or whole forest, to refine the difficult 3-present/5-absent paths."""
from pathlib import Path
import sys,json,requests,time
from fractions import Fraction
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from EmitGraph import emitgraph

def trace(n,g,mask,extra=()):
 rows,T=state_rows()[n];pres=[z for j,z in enumerate(SM) if mask>>j&1];absent=[z for z in SM if z not in pres];st=C.State(rows+list(extra),present=pres,absent=absent)
 if st.conflict:return []
 vs,es,ck=emitgraph(g);roots,_=graph(st,vs,es,T);roots=sorted((set(roots)|set(pres))-set(st.rows));ban=set(st.rows)|set(st.bad);adj=defaultdict(list);kids=defaultdict(list)
 for a,b in es:
  if a not in ban and b not in ban:adj[b].append(a)
 vs=set(roots);q=roots[:]
 for z in q:
  for a in adj[z]:
   if a not in vs:vs.add(a);q.append(a);kids[z].append(a)
 pool=prod(vs)*prod(st.rows);h0={z:max(1,V(st.D,z)) for z in roots};cost0=Fraction(st.S,st.X)*prod(Fraction(sig(z,(h+h%2)),z**(h+h%2)) for z,h in h0.items());
 if cost0>2:return []
 c=486-V(st.S,p);d=st.rows[t]-V(st.S,t)
 @cache
 def node(z,h):
  f=h+h%2;best=B+1;path=[]
  for _ in range(28):
   q=z**f
   if q>=best:break
   y=sig(z,f);a,b,ok=vm(z,f)
   if ok and a<=c and b<=d and all(y%x for x in st.bad):
    sub=[(j,V(y,j)) for j in kids[z] if y%j==0];amt=cost0*Fraction(y,q)*prod(Fraction(sig(j,g+g%2),j**(g+g%2)) for j,g in sub)
    if z in h0:
     k=h0[z]+h0[z]%2;amt*=Fraction(z**k,sig(z,k))
    if amt<=2:
     Cblk=[(j,strip_block(v,pool)) for j,v in blocks(z,f)];ch=[node(j,k) for j,k in sub];sc=q*prod(v for j,v in Cblk)*prod(x for x,ls in ch)
     if sc<best:best=sc;path=[(z,j,v.bit_length()) for j,v in Cblk if v>1]+[tup for x,ls in ch for tup in ls]
   f+=2
  return (z**f,[]) if z**f<best else (best,path)
 return [x for z in roots for x in node(z,h0[z])[1]]

def ranked():
 rawfiles=[*(HERE.glob('LoopDB*.json')),*(HERE/f for f in ('PublicHints.json','EmitHints.json','NextHints.json','TraceDB.json'))];old=set(k for f in rawfiles for k in json.loads(f.read_bytes()));score=Counter();xs=['2,2','2,8','8,2','2,30','8,30','28,2','4,2'];Z=503520251634863227
 for n in xs:
  for mask in ((0,1,2,5,9) if n.endswith('30') else (1,5,9)):
   paths=[()] if n not in ('2,2','8,2','2,8') else [(),*(( (Z,f),) for f in (2,4,10,16,18,22,28))]
   for ext in paths:
    for z,d,bits in trace(n,7,mask,ext):
     if bits>4 and z.bit_length()*d<5000 and f'{z}:{d}' not in old:score[z,d]+=min(400,bits)
 return sorted(score,key=lambda x:(-score[x],x))
if __name__=='__main__':
 archive=HERE/'MaskHints.json';db=json.loads(archive.read_bytes()) if archive.exists() else {};ses=requests.Session();ql=ranked();print('mask queries',len(ql),flush=True)
 for z,d in ql[:450]:
  k=f'{z}:{d}'
  if k in db:continue
  v=dict(blocks(z,d-1))[d]
  try:
   r=ses.get('https://factordb.com/api',params={'query':str(v)},timeout=15);r.raise_for_status();a=r.json();fs=[[int(q),int(h)] for q,h in a['factors']];assert all(q>1 and h>0 for q,h in fs) and prod(q**h for q,h in fs)==v;db[k]={'id':a['id'],'factors':fs};archive.write_text(json.dumps(db));print('hints',len(db),flush=True) if len(db)%30==0 else None
  except (ValueError,KeyError,requests.RequestException,AssertionError):pass
  time.sleep(.3)
