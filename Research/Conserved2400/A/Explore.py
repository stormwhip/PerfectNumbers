"""Discovery only (SymPy). No probable prime decisions are proof inputs."""
from functools import cache
from fractions import Fraction as F
from math import prod
from pathlib import Path
import sys,json,time
import sympy as s
A=(7**907-1)//6
OUT=Path(__file__).resolve().parent
_extras=json.loads((OUT/'extra.json').read_text()) if (OUT/'extra.json').exists() else {}
@cache
def vp(n):
 k=0
 while n%7==0:k+=1;n//=7
 return k
@cache
def cheap(p):return F(p*p,49**(vp(p*p+p+1) if p%7 in (2,4) else 0))
def sig(p,h):return (p**(h+1)-1)//(p-1)
@cache
def factors(p,h):
 n=sig(p,h)
 extra={(52379047267,4):[297134095231],(1093,18):[7076597938951485524293843],(3169,12):[13751549137,51206126365213,27495050288861117],(331,18):[282349518620419],(917087137,4):[31747594185191],(191,10):[34179328063]}.get((p,h),[])
 try: ds=s.factorint(n,limit=None if (p,h) in {(3348577,4),(13,40),(11,42),(1093,16)} else 12000)
 except ValueError: ds=list(s.primerange(3,12000))+[n]
 return tuple(int(x) for x in sorted(set(ds)|set(extra)|set(_extras.get(f'{p}:{h}',[]))) if x not in [2,7] and n%int(x)==0 and A%int(x) and s.isprime(x))
@cache
def I(p,h):return F(sig(p,h),p**h)
@cache
def eprice(p):return F(p**5,49**vp(sig(p,5)))

def make(loc,cap=200000):
 # q=0 means unresolved exterior; -1 means already internal
 cnt=0;opened=0;bound=10**(34 if loc=='in' else 55)
 def dfs(fs,fix,q,depth):
  nonlocal cnt,opened
  cnt+=1
  bases=fs|fix.keys(); avail=sorted((p for p in fs if p%4==1)) if q==0 else []
  def get(p,h):return F(p**h,49**vp(sig(p,h)))
  cost=prod(get(p,h) for p,h in fix.items())*prod(map(cheap,fs))
  # Unknown Euler might occupy a pending ordinary row. Allow it an appropriate discount.
  discount=min([F(1)]+[eprice(p)/cheap(p) for p in avail]); truecost=cost*discount
  if truecost>bound or 19 in bases or I(7,906)*prod(I(p,fix.get(p,2)) for p in bases)>2:return True
  if not fs or cnt>=cap or depth>22:opened+=1;return None
  # pick most likely forced split; optimize by its minimal one-step residual
  def getstop(p):
   stop=2
   while cost*discount*p**(stop-2)<=bound*(stop+1)**2:stop+=2
   return stop
  def score(p):
   ds=factors(p,2);r=prod(cheap(t) for t in ds if t not in bases);return (10**80 if 19 in ds or 5 in ds and 3 in bases else 0)+min(r,p**4)
  p=max(fs,key=score);stop=getstop(p);node={'p':p,'stop':stop,'row':{}}
  for h in [*range(2,stop,2),*([5] if p in avail else [])]:
   ds=factors(p,h);row=dfs((fs|set(ds))-{p}-fix.keys(),{**fix,p:h},p if h==5 else q,depth+1)
   node['row'][str(h)]=[ds,row]
  return node
 tree=dfs({3},{},-1 if loc=='in' else 0,0);print(loc,cnt,opened,flush=True);(OUT/(loc+'.json')).write_text(json.dumps(tree,separators=(',',':')));return tree
if __name__=='__main__':make(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 200000)
