"""Standalone proof at 282:52. No imported verifiers, factor bank, forests, or large primality claims."""
from math import gcd,prod,isqrt
from pathlib import Path
import json,sys
B=10**2400;ban=7*11*19
s=lambda p,e:(p**(e+1)-1)//(p-1)
def strip(x,z):
 while (d:=gcd(x,z))!=1:x//=d
 return x
def v(x,p):
 e=0
 while x%p==0:e+=1;x//=p
 return e
def check(P):
 X=prod(p**e for p,e in P);F=prod(s(p,e) for p,e in P);lock=sum(e%2 for p,e in P);assert lock<=1;F//=1+lock
 if gcd(F,ban)>1 or any(v(F,p)>e for p,e in P):return 0,True
 A=strip(F,prod(p for p,e in P));N=X*A
 # odd multiplicity costs distinct input layers. Coupon at 13 or37 impossible by explicit forbidden q+1.
 for t in (3,13,37):
  if v(A,t)%2 and (t%4==3 or lock or gcd(t+1,ban)>1):N*=t
 return N,N>B
def split(P,r):
 n,_=check(P);X=prod(p**e for p,e in P);F=prod(s(p,e) for p,e in P);A=strip(F//(1+sum(e%2 for p,e in P)),prod(p for p,e in P));a=v(A,r);assert a>=1;seed=X*(A//r**a);ex=[];tails=[]
 for sp in range(1+int(r%4==1 and not any(e%2 for p,e in P) and gcd(r+1,ban)==1)):
  e=a+((1-a)%4 if sp else a%2);step=4 if sp else 2
  while seed*r**e<=B:ex.append(e);e+=step
  tails.append([e,len(str(seed*r**e))-1]);assert seed*r**e>B
 return ex,tails
if __name__=='__main__':
 assert __debug__;P=[(31,2),(331,282),(1830611537,52)];
 for p,e in P+[(107,4),(211,2),(3,2),(13,2),(37,2)]:assert p>1 and all(p%k for k in range(2,isqrt(p)+1))
 assert 1830611537 in [p for p,e in P] and s(331,282)%1830611537==0
 out=[];es,t=split(P,107);left=[]
 for e in es:
  n,ok=check(P+[(107,e)])
  if not ok:left.append(e)
 out.append([107,es,t,left]);assert left==[4];P.append((107,4));es,t=split(P,211);left=[]
 for e in es:
  n,ok=check(P+[(211,e)])
  if not ok:left.append(e)
  if e==2:assert n>B and n>10**2401
 out.append([211,es,t,left]);assert not left;print(out,flush=True)
 if '--save' in sys.argv:(Path(__file__).parent/'Root31Lane.json').write_text(json.dumps(out)+'\n',encoding='utf8')
 else:assert json.loads((Path(__file__).parent/'Root31Lane.json').read_bytes())==out
