"""Exact k-limited 3-supply convolution of endpoint forest. No hidden shortcut equating d<856 to zero supply."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from AbEndpoint import *

def calc(cell,s,lam=1600,merge=True,kcap=None):
 k=856-s if kcap is None else kcap;y=3**s;q=2*y-1;assert 856-s<=k<=80;c=cells[cell];roots=c['present'];absent=bad*prod(c['absent_extra']);P0=absent;roots=list(roots)
 path=f'next970/nforests/{cell}-1.json'
 if path not in Z.NameToInfo:path=f'next970/nforests/{cell}-0.json'
 if path in Z.NameToInfo:ow=dict(json.loads(Z.read(path))['ow'])
 else:ow={t:int(p) for p,ls in ((c['forest'] or {}).get('edges') or {}).items() for t in ls}
 if merge:
  for nm in sorted(n for n in Z.namelist() if n.startswith('next970/nforests/') and n.endswith('.json')):
   for t,p in json.loads(Z.read(nm))['ow']:ow.setdefault(t,p)
 kids=defaultdict(list);edges=defaultdict(list);live=set(roots);todo=list(live)
 for t,p in ow.items():
  if t not in roots:kids[p].append(t)
 assert all(p<q and A%p and prime(p) and absent%p for p in roots)
 while todo:
  p=todo.pop()
  for t in kids[p]:
   if t>=q or not A%t or not prime(t) or absent%t==0:continue
   assert t not in live;live.add(t);todo.append(t);edges[p].append(t)
 pool=prod(live)*A*3;small=[p for p in sp if p>3 and absent%p];un=prod(small);cap=1000*hi(10)
 fee=lambda p:lam*(hi(p)-lo(p-1)); no=lambda p:max(0,fee(p)-hmin(p,absent)*lo(p)) if p<T else 0
 disc=sum(no(p) for p in small);keep=2*lo(T)-fee(T);den=2*lo(T);assert keep>0
 def con(f,g):return tuple(min(cap,min(f[i]+g[n-i] for i in range(n+1))) for n in range(k+1))
 @cache
 def node(p,d):
  h=max(2,d+d%2);x=p**h;de=no(p)-fee(p);best=[cap]*(k+1)
  while h*lo(p)+de<max(best):
   n=(x*p-1)//(p-1);b=0;z=n
   while z%3==0:b+=1;z//=3
   if b<=k and gcd(z,absent)==1:
    while (g:=gcd(z,pool))>1:z//=g
    v=h*lo(p)+de;u=z
    if gcd(un,u)>1:
     for t in small:
      if u%t:continue
      e=0
      while u%t==0:e+=1;u//=t
      v+=e*max(0,lo(t)-((fee(t)+hmin(t,absent)-1)//hmin(t,absent)))
    if u<q:v+=lo(u)*keep//den
    if v<max(best):
     ar=(cap,)*b+(v,)*(k+1-b)
     for t in edges[p]:
      if n%t==0:
       u=n;e=0
       while u%t==0:e+=1;u//=t
       ar=con(ar,node(t,e))
     best=[min(v,w) for v,w in zip(best,ar)]
   h+=2;x*=p*p
  return tuple(best)
 tab=(0,)*(k+1)
 for p in roots:tab=con(tab,node(p,1))
 base=X*q*max(A*R,2*q//3,q*y*A//(max(W,q)*(W//y+4)));return (lo(base)+tab[k]+lam*(lo(4)-hi(3)-1000)-disc)//hi(10)
if __name__=='__main__':print(calc(*map(int,sys.argv[1:])),flush=True)
