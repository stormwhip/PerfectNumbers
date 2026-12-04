"""Read-only integer forest bound for exact prefixes with a frozen hint book."""
from pathlib import Path
import sys,json,gzip
from hashlib import sha256
from functools import cache
from math import gcd,prod
H=Path(__file__).resolve().parent;R=H.parents[1]
sys.path.insert(0,str(H.parent/'Low'));import Exact as E
C=E.C;B=E.B;P=E.P;A,Y,T=sorted([int(q) for q,e in E.frozen['6']['factors']],reverse=True)[:3]
PREF=json.loads((H.parent/'Low/Prefix.json').read_bytes())['6']
BOOK=json.loads((H/'Hints.json').read_bytes());pool=set([q for row in BOOK['hints'].values() for q in row]); donors={}
for row in E.frozen.values():
 for q,z in row['best_forest']['owners']:donors.setdefault(int(z),set()).add(int(q));pool.add(int(q))
for key,ls in BOOK['hints'].items():
 z=int(key.split()[0]);donors.setdefault(z,set()).update(q for q in ls if q>2)
extra=json.loads((H/'ExtraECPP.json').read_bytes());pool.update(map(int,extra))
@cache
def prime(q):
 if str(q) in extra:
  n=q
  for row in extra[str(q)]:assert n==row[0];n=C.pc.level(*row)
  return C.pc.prime64(n)
 if q<2**64:return C.pc.prime64(q)
 if str(q) in E.chains:return E.prime(q)
 if str(q) in BOOK['pock']:
  fs=BOOK['pock'][str(q)];assert len(set(z for z,e,a in fs))==len(fs) and all(2<=z<q and e>=1 and prime(z) and pow(a,q-1,q)==1 and gcd(q,pow(a,(q-1)//z,q)-1)==1 for z,e,a in fs);f=prod(z**e for z,e,a in fs);assert (q-1)%f==0 and f*f>q;return True
 path=R/'NightOrder/ECPP'/(sha256(str(q).encode()).hexdigest()[:24]+'.json.gz');
 if not path.is_file():return False
 n=q
 for row in json.loads(gzip.decompress(path.read_bytes())):assert n==row[0];n=C.pc.level(*row)
 return C.pc.prime64(n)
@cache
def forced(p,e):
 n=C.sig_odd(p,e);return {q for q in pool if q>2 and n%q==0 and prime(q)}
@cache
def initial(b):return E.setup(6,b)[1:3]
def state(b,rows):
 pres,bad=E.BRANCHES[b];s=C.State([(7,18),(P,6),*rows],present=set(pres)-dict(rows).keys(),absent=bad);return s

def forest(b,rows,record=False):
 s=state(b,rows)
 if s.conflict or s.base>B or s.S*(1+int(s.fixed_euler))>=2*s.X:return None
 k,edges=initial(b); roots=(set(k)|set().union(*(forced(q,e) for q,e in rows))) - set(s.rows);roots={q for q in roots if s.D%q==0 or q in s.present};o=[];seen=set(roots)|set(s.rows)|set(s.bad)|{2}
 # Preserve useful ancestral owners before attaching additional children. If a
 # global donor label is forced (divides D), make it an independent root.
 def add(q,z):
  if q in seen or not prime(q):return
  seen.add(q)
  if s.D%q==0:roots.add(q)
  else:o.append((q,z))
 queue=list(sorted(roots));parents=set()
 for q,z in edges:
  if z in seen and z not in s.rows and z not in s.bad:add(q,z)
 queue.extend(q for q,z in o);queue.extend(roots)
 while queue:
  z=queue.pop(0)
  if z in parents:continue
  parents.add(z)
  for q in sorted(donors.get(z,())):
   if q not in seen:add(q,z);queue.extend([q] if q in seen else [])
 C.validate_forest(s,sorted(roots),o,64,prime)
 return C.Forest(s,sorted(roots),o,64,record=record)

def scan():
 out={}
 for b,ps in PREF.items():
  r=[]
  for i,j in ps:
   f=forest(b,((A,i),(Y,j)));v=f.lower()[0] if f else B+1
   if v<=B:r.append([i,j,v.bit_length()]);
  out[b]=r;print(b,len(r),r,flush=True)
 return out
if __name__=='__main__':scan()
