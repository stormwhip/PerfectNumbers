"""Optional heuristic expansion of Joint's certified forest + new root W."""
import json,sys
from pathlib import Path
from math import gcd,log10,prod
from functools import cache
from sympy import isprime,factorint,primerange
H=Path(__file__).resolve().parent;J=H.parent/'Joint';R=H.parents[1];sys.path.insert(0,str(J));import Replay as K
P,T,W=K.P,K.T,1292257026677746499683;A=K.A//W;roots=(419,T,W);nodes=set(roots);edges=[];ch={};pock={};seen=set();path=H/'Growth.json';rootbook=json.loads((J/'Book46.json').read_bytes());reg=json.loads((R/'Dec04Frontier2400/LowKeys/Registry.json').read_bytes())['ecpp']|json.loads((R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json').read_bytes())['ecpp'];pock={int(c):v for c,v in rootbook['pock'].items()}
def add(z,c):
 if c not in nodes and z in nodes and c not in (2,7,19,P) and A%c and pow(c,247,P)!=1 and c<2*P**39-1:
  nodes.add(c);edges.append((c,z));ch.setdefault(z,[]).append(c)
for c,z in rootbook['edges']:add(z,c)
if path.exists():
 j=json.loads(path.read_bytes());pock.update({int(c):e for c,e in j['pock'].items()});seen={tuple(row) for row in j['seen']}
 for c,z in j['edges']:add(z,c)
def witness(c,fs):
 rows=[];F=1
 for q,e in fs:
  for a in range(2,100):
   if pow(a,c-1,c)==1 and gcd(pow(a,(c-1)//q,c)-1,c)==1:break
  else:return False
  rows.append([q,e,a]);F*=q**e
 if F**2<=c:return False
 pock[c]=rows;return True
@cache
def prove(c):
 if c<2**64 or c in pock or str(c) in reg:return True
 if c.bit_length()>1200:return False
 for limit in [5000,100000]:
  ff=factorint(c-1,limit=limit);fs=[(int(q),int(e)) for q,e in ff.items() if isprime(q) and prove(int(q))];
  if witness(c,fs):return True
 return False
assert witness(W,[(276035884935101,1)])
for c in [3074739445283879589169,181037369476340738239,1369837230133871,82692102393234584626326780061,2238050722050882175943439389137489051241]:
 assert isprime(c) and prove(c);add(W,c)
@cache
def calc(z):
 best=10**401;pick=None;e=2
 while z**e<best:
  w=z**e;s=(w*z-1)//(z-1)
  if s%19:
   cs=[c for c in ch.get(z,[]) if s%c==0];b=w*prod(calc(c)[0] for c in cs)
   if b<best:best=b;pick=e,cs
  e+=2
 return best,pick
for it in range(120):
 calc.cache_clear();print(it,len(nodes),[round(log10(calc(z)[0]),3) for z in roots],flush=True);todo=[]
 def visit(z):
  e,cs=calc(z)[1]
  if (z,e) not in seen:todo.append((z,e))
  for c in cs:visit(c)
 for z in roots:visit(z)
 path.write_text(json.dumps(dict(edges=edges,pock=pock,seen=sorted(seen)),separators=(',',':'))+'\n')
 if not todo:break
 for z,e in todo:
  seen.add((z,e));s=(z**(e+1)-1)//(z-1);ff=factorint(s,limit=50000) if s.bit_length()<1400 else {a:1 for a in primerange(3,250000) if s%a==0}
  for c in sorted(map(int,ff),reverse=True):
   if c not in nodes and isprime(c) and prove(c):add(z,c)
