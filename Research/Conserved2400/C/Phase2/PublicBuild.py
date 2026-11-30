"""Compile optional public hints into independently checkable recursive order certificates and actual edges."""
from pathlib import Path
import sys,json,sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from PlusBuild import chain,book

def build():
 db=json.loads((HERE/'PublicHints.json').read_bytes());added=set();old=set(inputs('plus')[0]);ev=[]
 for k,r in db.items():
  z,d=map(int,k.split(':'));bl=dict(blocks(z,d-1))[d];assert prod(a**h for a,h in r['factors'])==bl
  for a,h in r['factors']:
   if a not in old and a not in (7,s,t,19) and sp.isprime(a) and chain(a):added.add(a);ev.append([z,d,a,h])
 print('roots',len(added),'certs',len(book),flush=True);edges=set();pr=[int(k) for k in sp.primerange(2,160000)];P=prod(pr);nxt=added
 for level in range(2):
  news=set()
  for z in sorted(nxt):
   for f in (2,4,6):
    if sig(z,f)%19==0:continue
    for d,v in blocks(z,f):
     g=gcd(v,P);fac=set()
     if g>1:
      for a in pr:
       if a>g:break
       if g%a==0:
        fac.add(a);g//=a
        while v%a==0:v//=a
     if 1<v<2**68:
      fac.update(int(a) for a in sp.factorint(v) if sp.isprime(a) and chain(int(a)))
     elif v.bit_length()<300 and sp.isprime(v) and chain(v):fac.add(v)
     for a in fac:
      if a not in (p,s,t,19,z):edges.add((a,z));news.add(a)
  nxt=news
  print('level',level,len(edges),len(book),flush=True)
 return {'roots':sorted(added),'edges':sorted(edges),'certs':book,'sources':ev}
if __name__=='__main__':
 r=build();(HERE/'Public.json').write_text(json.dumps(r))
