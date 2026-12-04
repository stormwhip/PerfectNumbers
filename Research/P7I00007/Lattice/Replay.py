"""Pure Python replay, no LLL, no numerical tolerances. Run without -O."""
from pathlib import Path
from math import gcd,comb
from collections import defaultdict,Counter
import json,gzip,sys
assert __debug__
base=Path(__file__).resolve().parent; crt=base.parent/'CRT'
P=4534166740403;A,t=divmod(sum(P**k for k in range(59)),1657512883366138664291);assert not t

def roots(u,o):
 m=118*P**u; out=set();h=1
 while True:
  h+=1;x=pow(h,(P-1)//o,P)
  if x!=1:break
 for j in range(1,o):
  x0=pow(x,j,P);p=P
  for k in range(1,u):
   b=(pow(x0,o,p*P)-1)//p;x0+=p*(-b*pow(o*pow(x0,o-1,P),-1,P)%P);p*=P
  z=x0+p*((1-x0)*pow(p,-1,118)%118);assert z%118==1 and pow(z,o,p)==1 and z%P!=1;out.add(z)
 assert len(out)==o-1;return sorted(out)

def check(u,o,d,l,h,z,w):
 m=118*P**u;a=-( (z-l)//m );b=(h-z)//m
 if w==['T']:
  assert b-a<=10000 and all(A%(z+m*k) for k in range(a,b+1));return
 c=(a+b)//2;T=b-c;assert T>0
 p,co=w; assert 2<=p<=131 and any(co) and sum(abs(v)*T**j for j,v in enumerate(co))<l**d
 # Evaluate Taylor coefficients around -v. Vanishing of first d modulo A
 # is exactly divisibility by (Y+v)^d in (Z/AZ)[Y].
 v=(c+z*pow(m,-1,A))%A
 for k in range(d):assert sum(co[j]*comb(j,k)*pow(-v,j-k,A) for j in range(k,len(co)))%A==0
 n=gcd(*co); coeff=[y//n%p for y in reversed(co)]
 for x in range(p):
  t=0
  for y in coeff:t=(t*x+y)%p
  assert t!=0

def main():
 covered=defaultdict(list);counts=Counter();Z={}
 for u in range(1,7):
  for o in (13,19):Z[u,o]=roots(u,o)
 paths=sorted(base.glob('W-*.jsonl.gz')) or sorted(base.glob('W-*.jsonl'))
 for path in paths:
  _,u,o=path.name.split('.')[0].split('-');u,o=int(u),int(o)
  with (gzip.open(path,'rt') if path.suffix=='.gz' else path.open()) as fp:
   for line in fp:
    d,l,h,z,w=json.loads(line);assert 1<l<=h and z in Z[u,o];check(u,o,d,l,h,z,w)
    covered[u,o,d,z].append((l,h));counts['trial' if w==['T'] else 'polynomial']+=1
 # independent coverage walk over input CRT rows. Check small uncovered gaps by testing A%r directly.
 C=json.loads((crt/'Certificate.json').read_text())['cases'];summary=[]
 for t in C:
  i,u=t['i'],t['u']
  if u!=4:continue
  m=118*P**u;rem=[]
  for o,g,d,l,h in t['gd']:
   ok=True
   for z in Z[u,o]:
    a=l
    for left,right in sorted(covered[u,o,d,z])+[(h+1,h+1)]:
     if a>h:break
     b=min(h,left-1); k=(a-z+m-1)//m;j=(b-z)//m
     if j>=k:
      if j-k>10000:ok=False;break
      assert all(A%(z+m*x) for x in range(k,j+1))
     a=max(a,right+1)
    if not ok:break
   if not ok:rem.append([o,g,d])
  print(i,u,'remaining',len(rem),'/',len(t['gd']),flush=True);summary.append(dict(i=i,u=u,rows=len(t['gd']),remaining=rem))
 print(dict(counts));return dict(counts=dict(counts),cells=summary)
if __name__=='__main__':
 result=main();p=base/'Summary.json'
 if '--save' in sys.argv:p.write_text(json.dumps(result,indent=1)+'\n')
 else:assert result==json.loads(p.read_text())
