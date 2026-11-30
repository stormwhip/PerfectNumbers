"""Cold stdlib arithmetic replay for fifth-power trees (historical price assumed)."""
from pathlib import Path
import json
from fractions import Fraction as F
from math import prod,gcd,isqrt
from functools import cache
P=Path(__file__).resolve().parent;A=(7**907-1)//6
hints=json.loads((P/'prime.json').read_text());ecfile=P/'ec.json';ell=json.loads(ecfile.read_text()) if ecfile.exists() else {}
import sys
sys.path.insert(0,str(P.parents[1]/'RootFiveNext'));from PrimeCheck import level,prime64
@cache
def prime(n):
 if n<10**8:return n>=2 and all(n%i for i in range(2,isqrt(n)+1))
 if str(n) not in hints:
  if n<2**64:return prime64(n)
  r=n
  for row in ell[str(n)]:assert row[0]==r;r=level(*row)
  return prime64(r)
 ds={int(a):b for a,b in hints[str(n)].items()};f=prod(a**b for a,b in ds.items());assert f*f>n and (n-1)%f==0
 for a,b in ds.items():
  assert 2<=a<n and b>0 and prime(a)
  assert any(pow(w,n-1,n)==1 and gcd(pow(w,(n-1)//a,n)-1,n)==1 for w in range(2,1024))
 return True
@cache
def v(n):
 d=0
 while not n%7:d+=1;n//=7
 return d
@cache
def sigma(p,h):return (p**(h+1)-1)//(p-1)
@cache
def price(p,h):return F(p**h,49**v(sigma(p,h)))
@cache
def bare(p):return F(p*p,49**(v(p*p+p+1) if p%7 in {2,4} else 0))
def check(loc):
 t=json.loads((P/(loc+'.json')).read_text());B=10**(34 if loc=='in' else 55);count=0;splits=0
 def walk(t,fs,fix,used):
  nonlocal count,splits
  count+=1
  avail={p for p in fs if p%4==1 and not used};base=prod(price(p,h) for p,h in fix.items())*prod(bare(p) for p in fs)
  C=base*min([F(1)]+[price(p,5)/bare(p) for p in avail]);allp=fs|fix.keys()
  if t is True:
   abundance=F(sigma(7,906),7**906)*prod(F(sigma(p,fix.get(p,2)),p**fix.get(p,2)) for p in allp)
   assert C>B or 19 in allp or abundance>2;return
  splits+=1;p=t['p'];h0=t['stop'];assert p in fs and h0>=2 and h0%2==0 and C*p**(h0-2)>B*(h0+1)**2
  assert set(map(int,t['row']))==set(range(2,h0,2))|({5} if p in avail else set())
  for hstr,(ds,node) in t['row'].items():
   h=int(hstr);assert all(prime(x) and x not in (2,7) and A%x and sigma(p,h)%x==0 for x in ds)
   walk(node,(fs|set(ds))-{p}-fix.keys(),{**fix,p:h},used or h==5)
 walk(t,{3},{},loc=='in');return count,splits
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 assert 579125*10**2400<10**111*7**2718 and A%3
 for loc in ('in','out'):print(loc,check(loc),'PASS')
