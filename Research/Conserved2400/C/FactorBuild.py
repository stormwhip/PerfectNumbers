"""Optional discovery only. Trial division on coordinate cyclotomics, then short ECM for selected larger blocks."""
from pathlib import Path
import sys,json,time
import sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parent));from Grid import *
from math import gcd
import time
nums=set();cs=set()
for n,(rows,T) in state_rows().items():
 for z,f in rows[1:]:cs.update((z,d,a) for d,a in blocks(z,f))
limit=int(sys.argv[1]);pr=list(sp.primerange(2,limit));P=prod(pr);print('trial',len(cs),limit,flush=True)
for z,d,a in sorted(cs):
 g=gcd(a,P);v=a
 if g!=1:
  for r in pr:
   if g==1:break
   if g%r==0:
    nums.add(int(r));g//=r
    while v%r==0:v//=r
 if 1<v<2**64 and sp.isprime(v):nums.add(int(v))
(H/'Trial.json').write_text(json.dumps(sorted(nums)));print('trial factors',len(nums),flush=True)
