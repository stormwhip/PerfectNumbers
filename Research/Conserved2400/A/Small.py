"""Complete next-smallest-prime fallback for otherwise rootless small q fibers."""
from Linear import *

@cache
def v3(n):
 j=0
 while n%3==0:j+=1;n//=3
 return j

@cache
def cheap_labels():
 # bound sum(1/(p-1)): for b(p)<=100, p <= 10*7^t; include every odd CRT candidate, including composites. Large depths use total count and a split at 1e9.
 roots=[2,4];m=7;xs=set();far=0
 for t in range(1,907):
  for r in roots:
   for a in range(10):
    x=r+a*m
    if x>1 and x%2 and x not in (7,19):
     if x<=10**9:xs.add(x)
     else:far+=1
  roots=[pow(r,7,m*7) for r in roots];m*=7
 return xs,far
@cache
def cheap_tail(L):
 xs,far=cheap_labels();return sum((F(1,x-1) for x in xs if x>L),F(0))+F(far,10**9)+F(109,10**7)

def gen(q):
 fix={3:2,13:1} if q==13 else {3:2,13:2,61:2,97:1};cap=200000;count=opens=0;B=10**55
 ps0=[int(x) for x in s.primerange(3,1000000) if x not in (7,19)]; specials=[p for p in ps0 if cheap(p)<p];
 @cache
 def cand(a):return [p for p in ps0 if a<p and p not in fix]
 def dfs(fs,fx,lo):
  nonlocal count,opens
  count+=1;bases=fs|fx.keys();c=prod(F(p**h,49**vp(sig(p,h))) for p,h in fx.items())*prod(map(cheap,fs));ab=I(7,906)*prod(I(p,fx.get(p,2)) for p in bases)
  if c>B or 19 in bases or ab>2 or sum(v3(sig(p,h)) for p,h in fx.items())>2 or any(prod(sig(p,h) for p,h in fx.items())%(r**(f+1))==0 for r,f in fx.items()):return True
  if count>cap:opens+=1;return None
  if not fs:
   # if all new bases >L, there are at most k of them by their actual size after paying the root and A once, and their abundance is <=(1+1/L)^k
   L=max(50,lo);k=0
   while c*100**(k+1)<=B:k+=1
   while cheap_tail(L)+F(k,L)>=1-ab/2:
    L=L*3//2+1
    if L>999999:break
   if L>999999:opens+=1;return None
   ps=[p for p in cand(lo) if p<=L and p not in bases];node={'L':L,'next':{}}
   for p in ps:node['next'][str(p)]=dfs({p},fx,p)
   return node
  def score(p):
   ds=factors(p,2);r=prod(cheap(t) for t in ds if t not in bases);return (10**80 if 19 in ds or 5 in ds else 0)+min(r,p**4)
  p=max(fs,key=score);stop=2
  while c*p**(stop-2)<=B*(stop+1)**2:stop+=2
  node={'p':p,'stop':stop,'row':{}}
  for h in range(2,stop,2):
   ds=factors(p,h);node['row'][str(h)]=[ds,dfs((fs|set(ds))-{p}-fx.keys(),{**fx,p:h},lo)]
  return node
 tree=dfs(set(),fix,2);print('small',q,count,opens,flush=True);(OUT/f'small{q}.json').write_text(json.dumps(tree,separators=(',',':')))
if __name__=='__main__':gen(int(sys.argv[1]))
