"""Extra forced copies from nonsquare, coprime cyclotomic blocks of fixed debt."""
from functools import cache
from math import gcd,isqrt,prod
P=4534166740403;A=17878280079193;Y=419
@cache
def phi(z,k):
 v=z**k-1
 for d in range(1,k):
  if k%d==0:v//=phi(z,d)
 return v
@cache
def small(n):
 v=bytearray(b'\1')*(n+1);v[:2]=b'\0\0'
 for x in range(2,isqrt(n)+1):
  if v[x]:v[x*x::x]=b'\0'*(1+(n-x*x)//x)
 return [p for p in range(3,n+1,2) if v[p]]
@cache
def rough(z,d,L):
 # For a prime l|Phi_d(z), ord_l(z)=d unless l|d. Thus test l|d separately.
 n=phi(z,d);fs=[]
 for p in small(L):
  if d%p and (p-1)%d:continue
  if n%p==0:
   while n%p==0:n//=p
   fs.append(p)
 return fs,n

def boost(ex,nodes,i,L=10**6):
 fixed=[(7,18),(P,30),*ex];support=prod(set(nodes)|{z for z,e in fixed});V=P**i;Q=2*V-1
 # Including q in the ordinary parity surcharge is invalid. Restrict to provably exterior blocks.
 pieces=[];res=1;sm=set()
 for z,e in fixed:
  for d in range(2,e+2):
   if (e+1)%d:continue
   f,n=rough(z,d,L);whole=phi(z,d);x=whole
   while (g:=gcd(x,support))>1:x//=g
   residual=x
   # Small primes outside universe supply independently, handled jointly later.
   for p in f:
    while residual%p==0:residual//=p
   res*=x;sm.update(f)
   if residual>1:pieces.append([residual,z==P or nc(residual,V,Q)])
 # Collapse all other inputs into other/res. Charge only isolated nonsquare opaque blocks.
 n=res;score=1;extras=[]
 for v,ext in pieces:
  h=n//v
  if not ext or gcd(v,h)>1 or isqrt(v)**2==v:continue
  score*=L+1;extras.append((len(str(v)),v.bit_length()))
 # The small part is exact and across all rows: odd valuation in the fixed exterior.
 smallproduct=res//prod(v for v,ext in pieces)
 for p in sm:
  if smallproduct%p==0:
   odd=False
   while smallproduct%p==0:smallproduct//=p;odd=not odd
   if odd:score*=p
 assert smallproduct==1
 return score,extras

def nc(n,V,Q):
 a=(-n)%V;a+=V*((n-a)*pow(V,-1,4)%4);a=a or 4*V
 return a>n//Q or (a+4*V>n//Q and n%a!=0)
