"""Optional deeper exact-divisor hint collection. Never required by the verifier."""
from pathlib import Path
import sys,json
import sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parent));from Batch import *
vv,ee,_=inputs(True);sources=set();edges=set();pr=list(sp.primerange(2,250000));mul=prod(pr)
for n,(rows,T) in state_rows().items():
 st=C.State(rows);sources.update(z for z in vv if st.D%z==0)
print('roots',len(sources),flush=True)
for level in range(2):
 nxt=set()
 for z in sorted(sources):
  for f in ((2,4,6) if level==0 else (2,4)):
   if sig(z,f)%19==0:continue
   for d,v in blocks(z,f):
    g=gcd(v,mul);fac=set()
    if g!=1:
     for r in pr:
      if g<r:break
      if g%r==0:
       fac.add(int(r));g//=r
       while v%r==0:v//=r
    if 1<v<2**64:
     if v.bit_length()<55 or not level:fac.update(int(k) for k in sp.factorint(v))
     elif sp.isprime(v):fac.add(v)
    elif not level and z==503520251634863227 and v.bit_length()<150:fac.update(int(k) for k in sp.factorint(v,limit=1500000) if k<2**64 and sp.isprime(k))
    for r in fac:
     if r not in (p,s,t,19,z):edges.add((r,z));nxt.add(r)
  if not level and z==503520251634863227:print('big root children',[a for a,b in edges if b==z],flush=True)
 sources=nxt
 print('layer',level,len(edges),flush=True);(H/'Layer.json').write_text(json.dumps(sorted(edges)))
