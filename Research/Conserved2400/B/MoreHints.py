"""Secondary discovery: greedily expand large p^h outputs at many small primes; proof uses only certification in Model."""
from pathlib import Path
from math import gcd,prod
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Check import *
from sympy import factorint,isprime
from sympy.ntheory import factorint as fi
from functools import cache
@cache
def divis(n):return [d for d in range(1,n+1) if n%d==0]

def hints(ps):
 fb=3*5*bad;rs={};seen=set();current=set(ps)
 for depth in range(2):
  nxt=set()
  for p in current:
   if p in seen:continue
   seen.add(p);vals={1:p-1}
   hi=161 if depth==0 and p<=179 else 61 if depth==0 else 13
   for b in range(3,hi+1,2):
    z=p**b-1
    for d in divis(b)[:-1]:z//=vals[d]
    vals[b]=z
    if gcd(z,fb)>1:continue
    for t in fi(z,limit=2000):
     t=int(t)
     if t<2**64 and t>2 and fb%t and isprime(t):
      rs.setdefault(t,set()).add(p)
      if t<10**8:nxt.add(t)
  current=nxt
 print('new endpoint factors',len(rs),flush=True);(HERE/'Bank.json').write_text(json.dumps([[t,sorted(ps)] for t,ps in sorted(rs.items())],separators=(',',':')))
if __name__=='__main__':hints([p for p in sieve(401) if p>=17 and bad%p])
