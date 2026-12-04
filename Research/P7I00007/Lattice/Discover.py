"""Optional python-flint discovery; Replay.py verifies output without LLL."""
import sys,json,math,time
from pathlib import Path
here=Path(__file__).resolve().parent; crt=here.parent/'CRT';sys.path[:0]=[str(crt/'.scratch'),str(crt)];sys.dont_write_bytecode=True
from flint import fmpz_mat
from Build import P,A,classes
C=json.loads((crt/'Certificate.json').read_text())['cases']

def find(u,o,d,l,h,z):
 m=118*P**u; a=(l-z+m-1)//m;b=(h-z)//m
 if b-a<10000:
  assert not any(A%(z+m*x)==0 for x in range(a,b+1));return ['T']
 # recenter to gain a bit
 c=(a+b)//2; T=b-c; v=(z*pow(m,-1,A)+c)%A
 # row determinant in dimension n: A^d T^(n(n-1)/2), n>d
 n0=math.sqrt(2*d*math.log(A)/math.log(T)); n0=max(d+1,round(n0));
 for n in [min(max(d+1,14),n0),n0]:
  if n>70:continue
  # This coarse cutoff affects only discovery, never soundness.
  if d*math.log(A)/n+(n-1)*math.log(T)/2 > d*math.log(l)+4:continue
  f=[math.comb(d,j)*pow(v,d-j,A)%A for j in range(d+1)];ts=[T**j for j in range(n)]
  mat=fmpz_mat([[ts[j]*(A*int(i==j) if i<d else (f[j-i+d] if i-d<=j<=i else 0)) for j in range(n)] for i in range(n)]).lll()
  for row in mat.tolist():
   if sum(map(abs,row))>=l**d:continue
   co=[int(val)//t for val,t in zip(row,ts)];gg=math.gcd(*co);pr=[k//gg for k in co]
   for p in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113,127,131):
    if all(sum(k*pow(x,j,p) for j,k in enumerate(pr))%p for x in range(p)):
     return [p,co]
 return None

def run(u,o):
 path=here/f'W-{u}-{o}.jsonl';out=path.open('w',encoding='utf8'); good=bad=0
 groups={}
 for t in C:
  if t['u']!=u:continue
  for order,g,d,l,h in t['gd']:
   if order!=o:continue
   if d in groups:groups[d]=min(groups[d][0],l),max(groups[d][1],h)
   else:groups[d]=(l,h)
 for d,(l,h) in sorted(groups.items()):
  if h<118*P**u*500:continue
  ix=0
  while l<=h:
   # Narrow bins limit polynomial norm loss versus r^d.
   H=min(h,l*1000); ok=True
   for z in classes(o,u):
    w=find(u,o,d,l,H,z)
    if w is None:ok=False;break
    print(json.dumps([d,l,H,z,w],separators=(',',':')),file=out,flush=True)
   good+=ok;bad+=not ok;ix+=1;l=H+1
  print(u,o,d,'cumulative bins',good,bad,flush=True)
if __name__=='__main__':run(*map(int,sys.argv[1:]))
