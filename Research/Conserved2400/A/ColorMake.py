"""Sparse search using *only* the actual assigned colour shares, including real tails."""
from OrderFast import *
from math import prod
k=8;w=7;c=23
@cache
def row(p,h):
 if p%3==1 and h%3==2:return None
 j=vp(sig(p,h));b=vp(p*p+p+1) if p%7 in (2,4) else 0;G=(p*p+p+1)//7**b if p%3==2 and b and h%3==2 else 1
 return F(p**((k if p%3==2 else 1)*h)*G**w,7**(c*j))
@cache
def lower(p,H):
 a=8 if p%3==2 else 1;b=vp(p*p+p+1) if p%7 in (2,4) else 0;best=None;h=H
 while True:
  z=row(p,h)
  if z is not None:best=z if best is None else min(best,z)
  h+=2
  if best is not None and p**(2*a)*(h+1)**c>=(h+3)**c and F(p**(a*h),7**(c*b)*(h+1)**c)>=best:return best

def make_color(r,budget):
 B=10**budget;cnt=opened=0
 def dfs(fs,fx):
  nonlocal cnt,opened
  cnt+=1;bs=fs|fx.keys();vals=[row(p,h) for p,h in fx.items()]
  if any(x is None for x in vals) or 3 in bs or 19 in bs or any(p<r for p in bs) or I(7,906)*prod(I(p,fx.get(p,2)) for p in bs)>2:return True
  vv=prod(vals)*prod(lower(p,2) for p in fs)
  if vv>B:return True
  if not fs:
   if upper(fx,r)<2:return True
   opened+=1;return None
  if cnt>=150000:opened+=1;return None
  def score(p):
   ds=fast(p,2);return (10**300 if p%3==1 or any(x in (3,19) or x<r for x in ds) else 0)+min(prod(x*x for x in ds if x not in bs),p**4)
  p=max(fs,key=score);stop=2;vv/=lower(p,2)
  while vv*lower(p,stop)<=B:stop+=2
  node={'p':p,'stop':stop,'row':{}}
  for h in range(2,stop,2):
   if row(p,h) is None:ds=()
   else:ds=fast(p,h)
   node['row'][str(h)]=[ds,dfs((fs|set(ds))-{p}-fx.keys(),{**fx,p:h})]
  return node
 t=dfs({r},{});print('color',r,budget,cnt,opened,flush=True);(OUT/f'Color{budget}-{r}.json').write_text(json.dumps(t,separators=(',',':')))
if __name__=='__main__':
 for r in (map(int,sys.argv[2:]) if len(sys.argv)>2 else (p for p in P0 if p<=73)):make_color(r,int(sys.argv[1]))
