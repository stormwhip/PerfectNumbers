"""46 live keys: gcd-free block square completion, exactly one Euler discount."""
from pathlib import Path
from math import gcd,isqrt,prod,lcm
from functools import cache
import json,sys
H=Path(__file__).resolve().parent; J=H.parents[1]/'JointFrontier2400'
@cache
def phi(p,n):
 return (p**n-1)//prod(phi(p,d) for d in range(1,n) if n%d==0)
def sieve(N):
 a=bytearray([1])*(N+1);a[0:2]=bytes(2)
 for i in range(2,isqrt(N)+1):
  if a[i]:a[i*i::i]=bytes((N-i*i)//i+1)
 return [i for i,b in enumerate(a) if b]
ps=sieve(100000);bound=ps[-1]+1

def evaluate(p,e):
 X=p**e;blocks=[];factors={}; A=(p*X-1)//(p-1);n=e+1
 for d in range(2,n+1):
  if n%d:continue
  b=phi(p,d)
  for t in ps:
   while b%t==0:factors[t]=factors.get(t,0)+1;b//=t
  if b>1:blocks.append((b,d))
 assert prod(t**h for t,h in factors.items())*prod(b for b,d in blocks)==A
 assert all(gcd(x,y)==1 for i,(x,_) in enumerate(blocks) for y,_ in blocks[:i]);records=[]
 for t,h in factors.items():
  if h%2:records.append((t,t if t%4!=1 else 1))
 for b,d in blocks:
  if isqrt(b)**2==b:continue
  # All factors > trial cap > n hence ord_r(p)=d, r=1 mod 2d (d odd).
  assert d%2 and n<bound
  T=1+((bound-1+2*d-1)//(2*d))*2*d
  # if b == 3 mod 4 an odd number of 3 mod 4 primes have odd multiplicity.
  # They cannot be Euler; their CRT class yields a potentially larger threshold.
  if b%4==3:
   while T%4!=3:T+=2*d
  records.append((T,T if b%4==3 else 1))
 v=prod(a for a,_ in records);res=min([v]+[v//a*b for a,b in records]);return [p,e,len(blocks),len(records),str(res),len(str(X*A))-1,len(str(X*A*res))-1]
if __name__=='__main__':
 f=json.loads((J/'OpenFrontier.json').read_text());rows=[evaluate(*map(int,key.split(','))) for key in f['KeyToShards']];assert len(rows)==46
 print('p,e,gcd-free rough blocks,odd bins,Euler-aware unpaid multiplier,baseline decimal floor,with correction floor');print('\n'.join(','.join(map(str,r)) for r in rows));print('strict improvement',sum(int(r[4])>1 for r in rows),'new integer floors',sum(r[-1]>r[-2] for r in rows),'raw closures',sum(r[-1]>=2400 for r in rows))
