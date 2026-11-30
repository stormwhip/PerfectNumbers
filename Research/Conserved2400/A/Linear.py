"""Discovery using ordinary subset prices and one possible linear Euler."""
from Explore import *
from collections import Counter

def make_linear(loc,smax,cap,smin=0):
 B=(10**62 if loc=='in' else 10**55*7**smax);cnt=opened=0
 @cache
 def possible(p):return loc!='in' and p%4==1 and smin<=vp(p+1)<=smax
 def dfs(fs,fix,q,depth):
  nonlocal cnt,opened
  cnt+=1;bases=fs|fix.keys();avail={p for p in fs if possible(p) and q==0};cost=prod(F(p**h,49**vp(sig(p,h))) for p,h in fix.items())*prod(map(cheap,fs));den=(10**55 if q>0 else B)
  # If unknown q is not in fs, its P>=7^-smax. If q in fs use its exact net in lieu of ordinary price.
  nc=min([cost/den]+[cost*F(p,49**vp(p+1))/cheap(p)/10**55 for p in avail]);ab=I(7,906)*prod(I(p,fix.get(p,2)) for p in bases);ab*=min([F(1)]+[I(p,1)/I(p,2) for p in avail]);
  if nc>1 or 19 in bases or ab>2:return True
  if not fs or cnt>=cap or depth>30:opened+=1;return None
  def score(p):
   ds=factors(p,2);r=prod(cheap(t) for t in ds if t not in bases);return (10**80 if 19 in ds or 5 in ds and 3 in bases else 0)+min(r,p**4)
  p=max(fs,key=score);stop=2
  while nc*p**(stop-2)<=(stop+1)**2:stop+=2
  node={'p':p,'stop':stop,'row':{}}
  for h in [*range(2,stop,2),*([1] if p in avail else [])]:
   ds=factors(p,h);tree=dfs((fs|set(ds))-{p}-fix.keys(),{**fix,p:h},p if h==1 else q,depth+1);node['row'][str(h)]=[ds,tree]
  return node
 tree=dfs({3},{},-1 if loc=='in' else 0,0);print(loc,smax,cnt,opened,flush=True);(OUT/('lin'+loc+str(smax)+(f'from{smin}' if smin else '')+'.json')).write_text(json.dumps(tree,separators=(',',':')))
if __name__=='__main__':make_linear(sys.argv[1],int(sys.argv[2]),100000,int(sys.argv[3]) if len(sys.argv)>3 else 0)
