"""Alternative integer test of the complete new i=38 cut. Uses neither interval data nor CRT(A)."""
from pathlib import Path
from math import gcd,prod
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Replay as J
P,T,X,A,B=J.P,J.T,J.X,J.A,J.B;Q=2*P**38-1;V=P**38

def root(n,g):
 # Newton's integer iteration, from above.
 a=1<<((n.bit_length()+g-1)//g)
 while True:
  b=((g-1)*a+n//a**(g-1))//g
  if b>=a:break
  a=b
 assert a**g<=n<(a+1)**g
 return a

def main():
 assert __debug__ and V==P**38
 # Re-evaluate the mass bottom-up (the main replay certifies graph primality/purity).
 book=json.loads((H/'Book46.json').read_bytes());kids={};values={}
 for c,z in book['edges']:kids.setdefault(z,[]).append(c)
 order=[419,T]+[c for c,z in book['edges']];assert len(set(order))==len(order)
 for z in reversed(order):
  bound=10**213;pw=z*z;s=1+z+pw
  while pw<=bound:
   if s%19:bound=min(bound,pw*prod(values[c] for c in kids.get(z,[]) if s%c==0))
   pw*=z*z;s=s*z*z+z+1
  values[z]=bound
 M=values[419]*values[T]
 # Intentionally omit the full improved forest credit. 10^212 suffices!
 M0=10**212;assert M>M0
 checked=[]
 for u in range(8):
  t=7-u
  if 2*X*M0*Q**2*P**(u+12*t)>3*B:checked.append([u,'size']);continue
  limit=B//(X*M0*Q*P**(12*t));nraw=0;mod=P**u
  for o in (13,19,247):
   roots=[pow(2,k*((P-1)//o),P) for k in range(1,o) if gcd(k,o)==1]
   for _ in range(1,u):
    p=P**_;roots=[z+p*((-((pow(z,o,P*p)-1)//p)*pow(o*z**(o-1),-1,P))%P) for z in roots]
   assert len(set(roots))==len(roots) and all(pow(z,o,mod)==1 for z in roots)
   for g in range(o-1,5032,2*o):
    if 3**g>limit:break
    l=max(3,1+root((2*Q*P**u)//3,g));h=root(limit,g)
    overlap=2*X*M0*Q**2*A*P**u>3*B
    if overlap:
     # If d>=ceil(g/2) then r^ceil(g/2)<=A. Otherwise g-d>floor(g/2),
     # so r^(floor(g/2)+1)<=B/(X*M0*Q*A). Use this loose, d-free bound.
     h=min(h,max(root(A,(g+1)//2),root(B//(X*M0*Q*A),g//2+1)))
    for z in roots:
     for r in range(l+(z-l)%mod,h+1,mod):
      if r%2==0:continue
      nraw+=1
      if overlap and A%r:continue
      s=(r**(g+1)-1)//(r-1);assert s<Q*V
      k=V-(s%V);assert k>=V or s%k!=0 or s//k<Q or (s//k)%4!=1
  checked.append([u,'bare roots',nraw])
 assert checked==[[u,'size'] for u in range(4)]+[[u,'bare roots',n] for u,n in zip(range(4,8),(42441,42441,42441,42440))]
 print('Alternate i=38 (deriving overlap only where necessary):',checked)
if __name__=='__main__':main()
