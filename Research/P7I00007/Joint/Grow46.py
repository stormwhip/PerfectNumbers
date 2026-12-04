"""Optional SymPy discovery. The arithmetic verifier never imports this script."""
from pathlib import Path
from functools import cache
from math import prod, gcd, log10
import json
from sympy import isprime, factorint, primerange
H=Path(__file__).resolve().parent; R=H.parents[1]; P=4534166740403; T=48658061674967; A=(P**47-1)//(P-1)//T; B=10**2400; roots=(419,T)
grown=json.loads((H.parent/'Forest/Grown.json').read_bytes()); reg=json.loads((R/'Dec04Frontier2400/LowKeys/Registry.json').read_bytes())['ecpp']; old=json.loads((R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json').read_bytes())['ecpp'];pock={int(q):rows for q,rows in grown['pock'].items()};edges=[];kids={};nodes=set(roots);seen=set();path=H/'Book46.json'
def add(z,c):
 if z not in nodes or c in nodes or c>=2*P**37-1 or c in (7,19,P,2) or A%c==0 or pow(c,247,P)==1:return
 nodes.add(c);edges.append((c,z));kids.setdefault(z,[]).append(c)
while True:
 n=len(nodes)
 for c,z in grown['edges']:add(z,c)
 if len(nodes)==n:break
if path.exists():
 j=json.loads(path.read_bytes());pock.update({int(c):v for c,v in j['pock'].items()});seen={tuple(x) for x in j['seen']}
 for c,z in j['edges']:add(z,c)
@cache
def prove(c):
 if c<2**64 or str(c) in reg or str(c) in old or c in pock:return True
 if c.bit_length()>1100:return False
 fs=[(int(q),int(e)) for q,e in factorint(c-1,limit=3000).items() if isprime(q) and prove(int(q))]; F=prod(q**e for q,e in fs)
 if F**2<=c:return False
 rows=[]
 for q,e in fs:
  for a in range(2,100):
   if pow(a,c-1,c)==1 and gcd(pow(a,(c-1)//q,c)-1,c)==1:break
  else:return False
  rows.append((q,e,a))
 pock[c]=rows;return True
@cache
def calc(z):
 best=B+1;pick=None
 for e in range(2,5032,2):
  if z**e>=best:break
  s=(z**(e+1)-1)//(z-1)
  if s%19:
   cs=[c for c in kids.get(z,[]) if s%c==0];v=z**e*prod(calc(c)[0] for c in cs)
   if v<best:best,pick=v,(e,cs)
 return best,pick
# These factors were found in a deeper optional factoring pass.
def witness(c,fs):
 rows=[]
 for q,e in fs:
  for a in range(2,100):
   if pow(a,c-1,c)==1 and gcd(pow(a,(c-1)//q,c)-1,c)==1:break
  else:raise ValueError(c)
  rows.append((q,e,a))
 pock[c]=rows
c=33940779648851599575901;witness(c,[(3123488899,1),(36221013047,1)]);add(T,c);add(T,812982313421)
witness(68267931939265532766436033549871821323121,[(1352414473,1),(81590067803,1),(988820291954861,1)]);add(T,68267931939265532766436033549871821323121)
witness(23395008781430336650385537,[(167315096979858407,1)]);witness(139387929050187135298213204637463151,[(23395008781430336650385537,1)])
for c in [139387929050187135298213204637463151,2754845251]:add(33940779648851599575901,c)
for c in [4362071891,2875269114820203641]:add(883,c)
path.write_text(json.dumps(dict(edges=edges,pock=pock,seen=sorted(seen)),separators=(',',':'))+'\n')
for it in range(250):
 calc.cache_clear();ms=[log10(calc(z)[0]) for z in roots];print(it,len(nodes),ms,flush=True)
 if sum(ms)>300:break
 todo=[]
 def visit(z):
  e,cs=calc(z)[1]
  if (z,e) not in seen:todo.append((z,e))
  for c in cs:visit(c)
 for z in roots:visit(z)
 if not todo:break
 for z,e in todo:
  seen.add((z,e));s=(z**(e+1)-1)//(z-1);fs=factorint(s,limit=5000) if s.bit_length()<1700 else {p:1 for p in primerange(3,60000) if s%p==0}
  for c in sorted(map(int,fs),reverse=True):
   if c not in nodes and isprime(c) and prove(c):add(z,c)
 path.write_text(json.dumps(dict(edges=edges,pock=pock,seen=sorted(seen)),separators=(',',':'))+'\n')
