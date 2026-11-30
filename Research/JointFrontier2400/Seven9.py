"""Self-contained h=9 replay from integers. No discovery database/library."""
from pathlib import Path
import gzip,json
from math import gcd,isqrt,prod
from fractions import Fraction as F
from functools import cache
P=Path(__file__).resolve().parent;cert=json.loads(gzip.decompress((P/'Seven9.json.gz').read_bytes()));A=(7**907-1)//6;C=10**55

def sieve(n):
 a=bytearray(b'\1')*(n+1);a[:2]=b'\0\0'
 for i in range(2,isqrt(n)+1):
  if a[i]:a[i*i::i]=bytes((n-i*i)//i+1)
 return a
s=sieve(300000);ps=[i for i in range(2,len(s)) if s[i]]
@cache
def prime(n):
 if n<2:return False
 if n<len(s):return bool(s[n])
 if n<=10**9:
  for d in ps:
   if d*d>n:return True
   if n%d==0:return False
  return True
 ds=cert['pc'][str(n)];f=prod(int(t)**e for t,e in ds.items());assert f*f>n and (n-1)%f==0 and all(e>0 and int(t)<n and prime(int(t)) for t,e in ds.items())
 return all(any(pow(a,n-1,n)==1 and gcd(n,pow(a,(n-1)//int(t),n)-1)==1 for a in range(2,256)) for t in ds)
def geom(p,f):return (p**(f+1)-1)//(p-1)
def val(n):
 j=0
 while n%7==0:j+=1;n//=7
 return j
def den(p):return 7**(val(p*p+p+1) if p%7 in (2,4) else 0)
def cheap(p):return F(p*p,den(p)**2)
def inventory():
 # q^7<C (since 7^u <=q), so any possible q is < 10^8.
 assert 10**56>C
 z={};m=1;u=0
 while m<10**8:
  a=5 if m==1 else 2*m-1
  for q in range(a,10**8,4*m):
   if q**9>C*m*m:break
   if val(q+1)!=u or not prime(q):continue
   S=geom(q,9);assert val(S)==u
   if S%19 and (S*q)%15:z[q]=[S,q**9,C*m*m,[]]
  m*=7;u+=1
 return z

def verify():
 z=inventory();n=len(z);hi=max(z)
 for p in ps[1:]:
  if p==7 or A%p==0:continue
  roots={p-1}
  if p==5:roots.add(1)
  if p%5==1:
   for a in range(2,p):
    g=pow(a,(p-1)//5,p)
    if g!=1:break
   assert g!=1 and pow(g,5,p)==1
   for j in range(1,5):
    x=pow(g,j,p);roots.update((x,p-x))
  for a in roots:
   for q in range(a+((1-a)*pow(p,-1,4)%4)*p,hi+1,4*p):
    if q not in z:continue
    row=z[q];assert row[0]%p==0 and p!=q and p not in row[3];row[1]*=p*p;row[2]*=den(p)**2;row[3].append(p)
    if row[1]>row[2]:del z[q]
 k=len(z);trees=0
 def check(q,fs,fixed,prem,t):
  base=prem*prod(cheap(p) for p in fs)
  if t is True:assert base>1;return
  p=t['split'];stop=t['stop'];assert stop>=2 and stop%2==0 and p in fs
  assert base*p**(stop-2)>(stop+1)**2
  rest=fs-{p};assert set(map(int,t['rows']))==set(range(2,stop,2))
  for f in range(2,stop,2):
   node=t['rows'][str(f)];S=geom(p,f);r=prem*F(p**f,7**(2*val(S)))
   if node is True:assert r*prod(map(cheap,rest))>1;continue
   ch=set(node['factors']);assert all(prime(x) and x not in (2,7) and A%x and S%x==0 for x in ch)
   if node.get('direct'):assert 19 in ch or {3,5}<=ch|fs|fixed|{q};continue
   check(q,(ch|rest)-fixed-{p,q},fixed|{p},r,node['tree'])
 for q,(S,l,r,arr) in z.items():
  fs=set(arr)
  for p in cert['hints'].get(str(q),[]):
   assert prime(p) and p not in (q,2,7) and S%p==0 and A%p
   if p not in fs:l*=p*p;r*=den(p)**2;fs.add(p)
  if l>r:continue
  node=cert['tree'][str(q)];fs=set(node['factors']);assert all(prime(p) and p not in (q,2,7) and S%p==0 and A%p for p in fs)
  check(q,fs,set(),F(q**9,C*7**(2*val(S))),node['tree']);trees+=1
 assert (n,k,trees)==(38831,1145,12);print('PASS exterior h=9',n,k,trees,'survivors 0')
if __name__=='__main__':
 if not __debug__:raise SystemExit('require assertions')
 verify()
