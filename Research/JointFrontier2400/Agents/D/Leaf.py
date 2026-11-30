"""Independent strict lower bounds on fixed subrows, ordinary/Euler, unlimited tails."""
from math import gcd,prod,isqrt
from functools import cache
B=10**2400;T=77192844961
ROOT=[29,2801,4733,2127431041,T];FACT={1:[17,2270377793],4:[5,19235220987001,369182413416614361459515514121],6:[7,43,31333,19131421,405179025475635209,2894007317630785053815399944343291],16:[13397],22:[13275371],24:[5,101]}
AUX={369182413416614361459515514121:[2,3,5,647,687707,6914360721400732219],2894007317630785053815399944343291:[2,5,7,96453067,428632940002206321578941],428632940002206321578941:[2,3,5,197,2179,16642203808318223]}
def sig(p,h):return (p**(h+1)-1)//(p-1)
def strip(n,b):
 while (v:=gcd(n,b))>1:n//=v
 return n
@cache
def prime(p):
 if p<2**64:
  # J. Sinclair deterministic witness set, also used by the frozen repository verifier
  if p in (2,3):return True
  if p<2 or not p%2:return False
  d=p-1; s=0
  while not d%2:d//=2;s+=1
  for a in (2,325,9375,28178,450775,9780504,1795265022):
   if a%p==0:continue
   u=pow(a,d,p)
   if u==1 or u==p-1:continue
   for i in range(s-1):
    u=u*u%p
    if u==p-1:break
   else:return False
  return True
 n=p-1
 for q in AUX[p]:
  assert prime(q) and not n%q and any(pow(b,p-1,p)==1 and gcd(pow(b,(p-1)//q,p)-1,p)==1 for b in range(2,1000))
  while not n%q:n//=q
 assert n==1;return True

def state(rows):
 x=prod(p**a for p,a in rows);fixed=prod(p for p,a in rows);raw=prod(sig(p,a) for p,a in rows);S=strip(raw,2);D=strip(S,fixed);u=sum(a%2 for p,a in rows)
 if u>1 or any(a%2 and (p%4!=1 or a%4!=1) for p,a in rows) or not S%19 or any(not S%p**(a+1) for p,a in rows) or raw>2*x or x*D>B:return None
 return x,D,u

def lower(rows,roots):
 x,D,u=state(rows);fixed=prod(p for p,a in rows);pool=fixed*prod(roots);base=x*D
 assert all(prime(p) and D%p==0 for p in roots)
 # Each unfixed forced base p is already prepaid to its valuation a in D.
 cost=[]
 for p in roots:
  v=1;n=D//p
  while n%p==0:v+=1;n//=p
  opts=[]
  for mode in (0,1):
   if mode and (u or p%4!=1):opts.append(B+1);continue
   step=(4 if mode else 2);h=v+((1 if mode else 0)-v)%step;best=B+1;raw=p**(h-v)
   while raw<best and raw*base<=B:
    S=strip(sig(p,h),2)
    if S%19 and all(S%z**(a+1) for z,a in rows):best=min(best,raw*strip(S,pool))
    raw*=p**step;h+=step
   opts.append(min(best,raw)) # monotone bare tail includes all later allowed exponents
  cost.append(opts)
 return min(base*prod(row[1 if i==j else 0] for i,row in enumerate(cost)) for j in [-1]+([] if u else list(range(len(cost)))))

def scan(f):
 q=max(FACT[f]+ROOT[:-1]);P=[(7,34),(T,f)];assert all(prime(z) for z in set(FACT[f]+ROOT+[7])); assert prod(ROOT)==sig(7,34) and strip(sig(T,f),2)%prod(FACT[f])==0;_,D,_=state(P); assert not D%q;direct=[];closed=[]
 for h in range(1,2401):
  if q**h>B:break
  rows=P+[(q,h)];s=state(rows)
  if s is None:continue
  roots=sorted(z for z in set(FACT[f]+ROOT[:-1]) if z not in dict(rows) and s[1]%z==0);direct.append(h);m=lower(rows,roots)
  if m>B:closed.append((h,len(str(m))-1))
 print(f,q,'direct',direct,'closed',closed,flush=True);return direct,closed
if __name__=='__main__':
 assert __debug__
 for f in FACT:scan(f)
