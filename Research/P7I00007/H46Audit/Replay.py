"""Independent h46 forest computation. No imports of repository code. Run without -O."""
from pathlib import Path
from math import gcd,prod,isqrt
from functools import cache
from collections import defaultdict,Counter
import json,sys
assert __debug__
H=Path(__file__).resolve().parent;R=H.parents[1]; nxt=H.parent/'H46Next'
def load(p):return json.loads(p.read_bytes())
P=4534166740403;T=48658061674967;W=1292257026677746499683;roots=(419,T,W);X=7**18*P**46;B=10**2400;cap=10**370;Q=2*P**37-1
A,t=divmod(sum(P**j for j in range(47)),T*W);assert t==0 and sum(7**j for j in range(19))==419*P
assert 7**18*3**2*5**2*2<sum(7**j for j in range(19))*13*31 # 3 & 5 both ordinary as q>=Q
assert cap*2<Q
book=load(nxt/'Growth.json');reg=load(R/'Dec04Frontier2400/LowKeys/Registry.json')['ecpp']|load(R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json')['ecpp'];cnt=Counter()
@cache
def prime(n):
 assert type(n)==int and n>=2
 if n<2**64:
  cnt['mr64']+=1
  if n%2==0:assert n==2;return
  d=n-1;r=(d&-d).bit_length()-1;d>>=r
  for base in (2,325,9375,28178,450775,9780504,1795265022):
   if base%n==0:continue
   a=pow(base,d,n)
   assert a==1 or any(pow(a,1<<j,n)==n-1 for j in range(r))
 elif str(n) in reg:
  cnt['ecpp']+=1
  for nn,t,h,a,pt in reg[str(n)]:
   assert int(nn)==n and n%2 and n%3;t,h,a=map(int,(t,h,a));x,y=map(int,pt);b=(y*y-x**3-a*x)%n;q,rr=divmod(n+1-t,h)
   assert rr==0 and 0<q<n and h>0 and t*t<4*n and gcd(4*a**3+27*b*b,n)==1 and q>(isqrt(isqrt(n))+2)**2
   def add(S,U):
    if S is None:return U
    if U is None:return S
    x,y=S;xx,yy=U
    if x!=xx:m=(yy-y)*pow(xx-x,-1,n)%n
    elif (y+yy)%n==0:return None
    else:assert y==yy;m=(3*x*x+a)*pow(2*y,-1,n)%n
    v=(m*m-x-xx)%n;w=(m*(x-v)-y)%n;assert (w*w-v**3-a*v-b)%n==0;return(v,w)
   def mul(k,S):
    v=None
    while k:
     if k%2:v=add(v,S)
     k//=2
     if k:S=add(S,S)
    return v
   S=mul(h,(x%n,y%n));assert S is not None and mul(q,S) is None;n=q
  assert n<2**64;prime(n)
 else:
  cnt['pocklington']+=1;fs={};F=1
  for p,e,a in book['pock'][str(n)]:
   assert 2<=p<n and e>=1 and p not in fs;prime(p);fs[p]=e;F*=p**e
   assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1
  assert (n-1)%F==0 and F>isqrt(n)

def main():
 nodes=list(roots);owned=set(nodes);ch=defaultdict(list)
 for c,z in book['edges']:
  assert z in owned and c not in owned;owned.add(c);nodes.append(c);ch[z].append(c)
 prime(P)
 for z in nodes:prime(z);assert z<Q and z not in (2,7,19,P) and A%z
 assert gcd(X*prod(nodes),A)==1
 rad=prod(nodes)*2*X*A
 def residue(s):
  v=s
  while (k:=gcd(v,rad))!=1:v//=k
  assert s%v==0;return v
 result={}
 for forbidden in (3*19,5*19):
  cost={};tested=0
  for z in reversed(nodes):
   zz=z*z;w=zz;s=1+z+zz;best=cap
   while w<best:
    # s is odd and no q is in its support. All s across distinct selected inputs multiply, by sigma multiplicativity.
    tested+=1;assert s%2 and s<Q
    if gcd(s,forbidden)==1:
     bounds=prod(cost[c] for c in ch[z] if s%c==0);raw=w*bounds
     if raw<best:best=min(best,raw*residue(s))
    w*=zz;s=s*zz+z+1
   cost[z]=best
  mass=prod(cost[z] for z in roots);rows=[]
  for i in range(37,46):
   lb=X*A*(2*P**i-1)*mass;assert lb>B;rows.append([i,len(str(lb))-1])
  result[forbidden]=dict(roots=[cost[z] for z in roots],tested=tested,lower_decades=rows)
  print(forbidden,tested,rows)
 print(len(nodes),dict(cnt));return dict(nodes=len(nodes),prime_methods=cnt,branches=result)
if __name__=='__main__':
 j=json.dumps(main(),indent=1)+'\n';p=H/'Result.json'
 if sys.argv[1:]==['--write']:p.write_text(j)
 else:assert not sys.argv[1:] and p.read_text()==j
