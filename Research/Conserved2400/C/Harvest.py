"""Optional factor discovery; output is untrusted until integer certificate replay."""
from pathlib import Path
import sys,json,sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parent));from Grid import *
coords=sorted({(z,d,v) for rows,T in state_rows().values() for z,f in rows[1:] for d,v in blocks(z,f)},key=lambda x:x[-1]);atoms=set(json.loads((H/'Trial.json').read_bytes()))|set(json.loads((H/'Seeds.json').read_bytes()));book={};new=set();pr=[int(r) for r in sp.primerange(2,100000)];mul=prod(pr)
@cache
def certify(z):
 if z in VS or z<2**64:return bool(sp.isprime(z))
 if not sp.isprime(z):return False
 fs=sp.factorint(z-1,limit=30000);parts=[[int(a),int(h)] for a,h in fs.items() if sp.isprime(a) and certify(int(a))];F=prod(a**h for a,h in parts)
 if F*F<=z:return False
 ws=[]
 for a,h in parts:
  w=next((w for w in range(2,1000) if pow(w,z-1,z)==1 and gcd(pow(w,(z-1)//a,z)-1,z)==1),None)
  if w is None:return False
  ws.append([a,h,w])
 book[z]=ws;return True
for z,d,v in coords:
 for r in atoms:
  while v%r==0:v//=r
 if v==1:continue
 if v.bit_length()<235:fac=sp.factorint(v,limit=50000)
 else:fac={v:1} # trial/known factors removed above
 for r in fac:
  if certify(int(r)):new.add(int(r))
print('extra',len(new),'book',len(book),flush=True);adj=set();allr=atoms|new
for z in sorted(allr):
 for f in (2,4,6):
  if sig(z,f)%19==0:continue
  for d,v in blocks(z,f):
   g=gcd(v,mul)
   if g>1:
    for r in pr:
     if r>g:break
     if g%r==0:
      if r not in (p,s,t,19,z):adj.add((r,z))
      g//=r
      while v%r==0:v//=r
   if v>1 and v.bit_length()<260 and certify(v) and v not in (p,s,t,19,z):adj.add((v,z))
print('new edges',len(adj),'book',len(book),flush=True);(H/'More.json').write_text(json.dumps({'verts':sorted(allr|{j for j,z in adj}),'edges':sorted(adj),'pock':book},sort_keys=True))
