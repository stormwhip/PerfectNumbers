"""Certificate-free exhaustive factorization of x^2+x+1 for every small prime x, via sieving both order-three residue classes."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));from Verify import primes

def all_outputs(hi):
 ps=primes(hi+1);d={x:x*x+x+1 for x in ps if 3<=x<=hi};fac={x:set() for x in d}
 for p in ps:
  if p==3:roots=[1]
  elif p%3!=1:continue
  else:
   a=2
   while (r:=pow(a,(p-1)//3,p))==1:a+=1
   roots=[r,r*r%p];assert len(set(roots))==2 and all((z*z+z+1)%p==0 for z in roots)
  for z in roots:
   for x in range(z,hi+1,p):
    if x not in d:continue
    assert d[x]%p==0;fac[x].add(p)
    while d[x]%p==0:d[x]//=p
 for x,n in d.items():
  if n>1:fac[x].add(n)
 return fac
if __name__=='__main__':
 f=all_outputs(330000);print(len(f),sum(map(len,f.values())))
