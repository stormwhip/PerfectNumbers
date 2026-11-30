"""At s>=116 any q-emitter supplies >=25 seven units (higher threshold at greater s)."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Check import *

def run(depth,jcap):
 cutoff=10**111*7**jcap
 T=json.loads((P/'linout115from3.json').read_text());labels={3};records=0;splits=0
 def scan(node,fs,fx):
  nonlocal splits,records
  records+=1;bs=fs|fx.keys();c=prod(price(p,h) for p,h in fx.items())*prod(bare(p) for p in fs)
  if node is True:
   I=lambda p,h:F(sigma(p,h),p**h)
   assert c>cutoff or 19 in bs or I(7,906)*prod(I(p,fx.get(p,2)) for p in bs)>2;return
  splits+=1;p=node['p'];H=node['stop'];assert p in fs and H>=2 and H%2==0 and c*p**(H-2)>cutoff*(H+1)**2
  for h in range(2,H,2):
   ds,ch=node['row'][str(h)];assert all(prime(x) and A%x and x not in (2,7) and sigma(p,h)%x==0 for x in ds);labels.update(ds);scan(ch,(fs|set(ds))-{p}-fx.keys(),{**fx,p:h})
 scan(T,{3},{})
 M=7**depth;assert M>10**97*7**jcap;U=10**2400//(7**906*A*(2*M-1));count=0;hit=[]
 for p in sorted(labels):
  assert (p+1)%M!=0
  # p lies outside A and is not Euler. Bound h by the mandatory disjoint rows X,A,q,p^h.
  n=1;s=1
  while n*p*p<=U:
   n*=p*p;s=s*p*p+(p+1);assert s%p==1
   j=v(s)
   if j>jcap:continue
   u=s//7**j;count+=1;w=(-u)%M
   if not 0<w<10**97*7**j or u%w:continue
   q=u//w
   if q%4==1 and q>=2*M-1 and (q+1)%M==0:hit.append((p,q))
 assert not hit,hit;print('depth >=',depth,'impossible emitter capacity <=',jcap,'nodes/splits/labels/exponents',records,splits,len(labels),count)
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 for d,j in [(116,0),(123,7),(162,47)]:run(d,j)
