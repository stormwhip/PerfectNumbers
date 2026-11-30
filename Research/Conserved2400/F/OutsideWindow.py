"""Complete exterior-emitter terminal. Filter only proper divisors/nontrivial Fermat witnesses.
For q prime its order-o subgroup is cyclic; every candidate r<q is a representative.
"""
from pathlib import Path
from math import gcd,isqrt
from collections import Counter
import sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'B'));import Check as C
sys.path.insert(0,str(H.parents[1]/'UnifiedEvening2400/E/Deep3'))
from functools import cache
@cache
def divisors(o):return [p for p in range(2,o+1) if o%p==0 and all(p%d for d in range(2,isqrt(p)+1))]

def scan(s,M,out,fast=False,index=0,chunks=1):
 # If emitter is charged, first exclude candidate endpoints by directly testing q|sigma(r^h)
 # or bound its exponent with the *unrefunded* price times its own credit.
 Y=3**s;k=856-s;den=min(C.X*M[k-i]*max(C.A*C.R,C.Rp**(2*i)) for i in range(k+1));cap=(isqrt((3*C.B)//(2*den))+1)//(2*Y)
 assert 0<=cap<=100000000 and 2*Y-1>1000000,'window too large for this replay'
 assert 0<=index<chunks; start=1+cap*index//chunks; stop=cap*(index+1)//chunks;length=stop-start+1
 ps=C.sieve(1000000);live=bytearray([1])*length
 def cut(p,a):
  a=(a-start)%p
  if a<length:live[a::p]=bytes((length-1-a)//p+1)
 for p in [2,3,7,11,13,19,31]:cut(p,0)
 for p in ps[2:]:cut(p,pow(2*Y,-1,p))
 power=pow
 if fast:
  from FastMod import pp
  for a in (2,3,5):assert pp(a,2*Y-2,2*Y-1)==pow(a,2*Y-2,2*Y-1)
  power=pp
 c=Counter(); refund=1<<((max(out.values())+31)//32)
 # Bare r^h cost only, allowing worst refund on those q candidates that remain.
 for m in range(start+(1-start)%2,stop+1,2):
  if not live[m-start]:continue
  q=2*m*Y-1;box=(C.B*refund)//(den*q)
  assert q**4>box
  orders=[o for o in range(5,2001,2) if o%3 and (q-1)%o==0 and 5**(o-1)<=box];assert 5**2000>box
  if not orders:c['no-order']+=1;continue
  if power(2,q-1,q)!=1:c['fermat']+=1;continue
  c['conditional-q']+=1
  for o in orders:
   for b in range(2,1001):
    z=power(b,(q-1)//o,q)
    if pow(z,o,q)==1 and all(pow(z,o//p,q)!=1 for p in divisors(o)):break
   else:raise ValueError(('no full subgroup',q,o))
   r=1
   for h in range(1,o):
    r=r*z%q
    if gcd(h,o)!=1 or r<5 or not r%2:continue
    if (r.bit_length()-1)*(o-1)>=box.bit_length():continue
    assert r**(o-1)>box or C.bad%r==0 or C.A%r==0 or ((r**o-1)//(r-1))%q,('live',s,m,o,r)
   c['subgroups']+=1
 print(s,(start,stop),dict(c),'PASS',flush=True);return c

def part(arg):return scan(*arg)
if __name__=='__main__':
 L=int(sys.argv[1]);s=int(sys.argv[2]);M,d=C.price(L);fast='--openssl' in sys.argv
 if '--tier' in sys.argv:
  from Tier import tierprice,EDGES
  assert L==5000003;M=tierprice()
  for p,t,w in EDGES:d[t]+=32*w
 n=int(sys.argv[sys.argv.index('--workers')+1]) if '--workers' in sys.argv else 1
 if n==1:scan(s,M,d,fast)
 else:
  from concurrent.futures import ProcessPoolExecutor
  with ProcessPoolExecutor(max_workers=n) as exe:counts=list(exe.map(part,[(s,M,d,fast,i,n) for i in range(n)]))
  print('total',s,dict(sum(counts,Counter())),flush=True)
