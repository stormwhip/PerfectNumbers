"""Discovery: ordered least ordinary root in the no-three case at deep Euler. Produces one tree per root."""
from Explore import *
from math import isqrt
import os
P0=[int(p) for p in s.primerange(5,10000) if p not in (7,19)];cap=int(os.environ.get('ORD_LIMIT','150000'))

def upper(fixed,lo):
 # For a given number of sorted outside bases, giving the largest one exponent one minimizes the relaxed input.
 ax=F(7,6)*prod(I(p,h) for p,h in fixed.items());area=7**906*prod(p**h for p,h in fixed.items())
 for p in P0:
  if p<=lo or p in fixed:continue
  area*=p*p
  if area>p*10**2400:return ax
  ax*=F(p,p-1)
 raise AssertionError('sieve cutoff')

def make(r,budget,kind='bare'):
 B=10**budget;cnt=opened=0
 def dfs(fs,fx):
  nonlocal cnt,opened
  cnt+=1;bs=fs|fx.keys();V=(prod(p**h for p,h in fx.items())*prod(p*p for p in fs) if kind=='bare' else prod(F(p**h,49**vp(sig(p,h))) for p,h in fx.items())*prod(cheap(p) for p in fs))
  if V>B or (r!=3 and 3 in bs) or 19 in bs or any(p<r for p in bs) or I(7,906)*prod(I(p,fx.get(p,2)) for p in bs)>2:return True
  if r==3 and fx:
   outputs=prod(sig(p,h) for p,h in fx.items())
   if any(outputs%p**(h+1)==0 for p,h in fx.items()):return True
  if cnt>cap:opened+=1;return None
  if not fs:
   if upper(fx,r)<2:return True
   opened+=1;return None
  def score(p):
   ds=factors(p,2);return (10**100 if any(x==19 or (x==3 and r!=3) or x<r or (x==5 and r==3) for x in ds) else 0)+min(prod(x*x for x in ds if x not in bs),p**4)
  p=max(fs,key=score);stop=2
  while V*p**(stop-2)<=B*((stop+1)**2 if kind!='bare' else 1):stop+=2
  node={'p':p,'stop':stop,'row':{}}
  for h in range(2,stop,2):
   ds=factors(p,h);node['row'][str(h)]=[ds,dfs((fs|set(ds))-{p}-fx.keys(),{**fx,p:h})]
  return node
 t=dfs({r},{});print('ordered',r,budget,cnt,opened,flush=True);(OUT/f'Ord{kind}{budget}-{r}.json').write_text(json.dumps(t,separators=(',',':')))
if __name__=='__main__':
 for r in (map(int,sys.argv[2:]) if len(sys.argv)>2 else (p for p in P0 if p<=73)):make(r,int(sys.argv[1]),os.environ.get('ORD_PRICE','bare'))
