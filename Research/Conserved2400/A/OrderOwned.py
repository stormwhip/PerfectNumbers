"""Enumerate ordinary rows plus the actual linear Euler owner; uncovered rootless states are made explicit."""
from OrderFast import *

def owned(r,budget):
 B=10**budget;cnt=op=0
 def dfs(fs,fx,q):
  nonlocal cnt,op
  cnt+=1;bs=fs|fx.keys();cost=prod(F(p**h,49**vp(sig(p,h))) for p,h in fx.items())*prod(cheap(p) for p in fs)
  avail={p for p in fs if p%4==1} if not q else set();discount=min([F(1)]+[F(p,49**vp(p+1))/cheap(p) for p in avail]);v=cost*discount
  ab=I(7,906)*prod(I(p,fx.get(p,2)) for p in bs)*min([F(1)]+[I(p,1)/I(p,2) for p in avail]);cap=10**55 if q and vp(q+1)<=115 else B
  if v>cap or 3 in bs or 19 in bs or any(p<r for p in bs) or ab>2:return True
  if not fs:
   if fx=={13:1}:
    assert upper(fx,107)<2
    return {'second':{str(p):dfs({p},fx,q) for p in P0 if 13<p<=107}}
   if upper(fx,r)<2:return True
   op+=1;return None
  def score(p):
   ds=fast(p,2);return (10**100 if any(x in (3,19) or x<r for x in ds) else 0)+min(prod(x*x for x in ds if x not in bs),p**4)
  p=max(fs,key=score);stop=2
  while v*p**(stop-2)<=cap*(stop+1)**2:stop+=2
  node={'p':p,'stop':stop,'row':{}}
  for h in [*range(2,stop,2),*([1] if p in avail else [])]:
   ds=fast(p,h);node['row'][str(h)]=[ds,dfs((fs|set(ds))-{p}-fx.keys(),{**fx,p:h},p if h==1 else q)]
  return node
 t=dfs({r},{},0);print('own',r,budget,cnt,op,flush=True);(OUT/f'OrdOwn{budget}-{r}.json').write_text(json.dumps(t,separators=(',',':')))
if __name__=='__main__':
 for r in (map(int,sys.argv[2:]) if len(sys.argv)>2 else (p for p in P0 if p<=73)):owned(r,int(sys.argv[1]))
