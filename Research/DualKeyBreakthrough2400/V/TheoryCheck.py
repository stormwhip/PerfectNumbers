"""Single direction m scan for every odd-support candidate, independent prime stripping and receipt arithmetic."""
from math import gcd,isqrt,prod,lcm
from pathlib import Path
import json
H=Path(__file__).resolve().parent;S=[r for r in range(2,100001) if all(r%j for j in range(2,isqrt(r)+1))];T=5000

def check(o):
 p=o['p'];e=o['e'];N=e+1;cycl={}; blocks={}; X=p**e; A=(p**N-1)//(p-1); orig=A;named={}
 for r in S:
  k=0
  while orig%r==0:k+=1;orig//=r
  if k%2:named[r]=k
 for d in range(1,N+1):
  if N%d:continue
  v=(p**d-1)//prod(w for a,w in cycl.items() if d%a==0);cycl[d]=v;r=gcd(v,orig)
  if isqrt(r)**2==r:continue
  w=99992
  while w%(2*d)!=1 or (r%4==3 and w%4!=3):w+=1
  blocks[d]=(r,w)
 assert orig==prod(gcd(orig,w) for d,w in cycl.items()); base=prod(named)*prod(w for r,w in blocks.values());prior=[base];new=[base];coords={}
 for r in named:
  if r%4!=1:continue
  m=(r+1)//2
  while m%p==0:m//=p
  prior.append(base//r);new.append(max(base//r,lcm(prod(named)//r,m)));coords['named',r]=(m,new[-1])
 for d,(r,w) in blocks.items():
  if r%4!=1:continue
  m0=T;t=1
  for i in range(e+1):
   if 2*t-1>r:break
   if t%d:
    for m in range(1,m0,2):
     if t*m%d!=1:continue
     q=2*t*m-1
     if q>r:break
     if q>100000 and r%q==0:m0=m;break
   t*=p
  prior.append(base//w);new.append(max(base//w,m0));coords['rough',d]=(m0,new[-1])
 assert coords=={(typ,id):(m,pr) for typ,id,m,pr in o['euler']};assert (min(prior),min(new),base)==(o['old'],o['new'],o['base']);assert [len(str(X*A*k))-1 for k in (min(prior),min(new))]==[o['old_floor'],o['new_floor']]
if __name__=='__main__':
 rows=json.loads((H.parent/'Theory/Scan.json').read_bytes())['rows'];fr=json.loads((H.parents[1]/'Conserved2400/OpenFrontier.json').read_bytes());assert len(rows)==44 and {f"{r['p']},{r['e']}" for r in rows}==set(fr['KeyToShards']);[check(o) for o in rows];print('44 keys independently checked; floor improvements:',sum(o['new_floor']>o['old_floor'] for o in rows),'closures:',sum(o['new_floor']>=2400 for o in rows))
