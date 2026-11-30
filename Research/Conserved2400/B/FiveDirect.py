"""Positive-five endpoint: exponent-conditioned tree, fully unnormalized zero-three mass, preserving 5^d as separate row; do not charge 5-supply."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from PlusFive import *

def run(d):
 assert gcd((5**(d+1)-1)//4,3*bad)==1
 a={};path=f'next970/forests/{d}-1.json'
 if path in Z.NameToInfo:a=dict(json.loads(Z.read(path))['owners'])
 for p in fact5(d):a[p]=5
 for nm in sorted(n for n in Z.namelist() if n.startswith('next970/nforests/') and n.endswith('.json')):
  for t,p in json.loads(Z.read(nm))['ow']:a.setdefault(t,p)
 ch=defaultdict(list)
 for t,p in a.items():
  if t!=5:ch[p].append(t)
 todo=[5];live={5};edges=defaultdict(list)
 while todo:
  p=todo.pop()
  for t in ch[p]:
   if t>=Q or not A%t or not prime(t):continue
   assert t not in live;live.add(t);todo.append(t);edges[p].append(t)
 P=prod(live)*A;cap=10**800
 @cache
 def node(p,k):
  h=d if p==5 else max(2,k+k%2);x=p**h;best=cap
  while x<best:
   n=(x*p-1)//(p-1)
   if gcd(n,3*bad)==1:
    v=n;g=gcd(v,P)
    while g>1:v//=g;g=gcd(v,P)
    z=x*(v if v<Q else 1)
    for t in edges[p]:
     if z>=best:break
     e=0;u=n
     while u%t==0:e+=1;u//=t
     if e:z*=node(t,e)
    best=min(best,z)
   if p==5:break
   h+=2;x*=p*p
  return best
 base=X*Q*max(A*R,2*Q//3,Q*X*A//(max(W,Q)*7));return (len(str(base*node(5,1)))-1,len(live))
if __name__=='__main__':
 for d in map(int,sys.argv[1:]):print(d,run(d),flush=True)
