"""Exact complement-residue certificate for E3 exterior emitters. No external packages."""
import sys,gzip,json
from pathlib import Path
from collections import Counter
from math import gcd,isqrt
H=Path(__file__).resolve().parent; J=H.parents[1]/'JointFrontier2400'/'Agents';sys.path.insert(0,str(J/'V'))
import AuditE3 as V
B=10**2400; X=3**856; A=(3*X-1)//2; mod=3**180

def check(d):
 # Charges only decrease during repair. Restrict even h by the known r^h | N/(X q).
 room=B//(X*(2*3**759-1)); cnt=0;top=0
 for t,w in d.items():
  cap=1<<((w+31)//32);top=max(cap,top);assert cap<mod
  step=t*t; maxh=2
  while step**maxh<=room:maxh*=2
  lo=maxh//2; hi=maxh
  while hi-lo>1:
   m=(hi+lo)//2
   if step**m<=room:lo=m
   else:hi=m
  # all even powers t^(2j), 1<=j<=lo. Work modulo a divisor of 3^s.
  y=1;inc=t+1
  for j in range(1,lo+1):
   y=(step*y+inc)%mod
   assert (-y)%mod>=cap,(t,j,w);cnt+=1
 print('endpoints',len(d),'exponents',cnt,'unrepaired max refund bits',top.bit_length()-1)

def scan(M):
 ps=V.sieve(600);last=[];unclosed=[]
 for s in range(759,857):
  k=856-s;y=3**s;m=1
  while gcd(m,3*V.bad)!=1 or any((2*m*y-1)%p==0 for p in ps):m+=2
  q=2*y*m-1
  weight=min(2*X*M[k-i]*max(A*V.R,V.Rp**(2*i)) for i in range(k+1));cap=(isqrt(3*B//weight)+1)//(2*y)
  if weight*q*q>3*B:last.append(s);continue
  if cap<=100000:
   cand=[m for m in range(1,cap+1,2) if gcd(m,3*V.bad)==1];alive=[m for m in cand if pow(2,2*y*m-2,2*y*m-1)==1];print('short',s,cap,len(cand),len(alive))
   if not alive:last.append(s);continue
  unclosed.append(s)
 print('external all m closed:',last,'first remaining:',unclosed[:1]);return last
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions are required')
 L=int(sys.argv[1]) if len(sys.argv)>1 else 5000003
 if L==1000000:
  M,_=V.price(L);d=Counter()
  for p,t,w in json.load(gzip.open(J/'C'/'Dual1000000.json.gz')):d[t]+=w
 else:
  sys.path.insert(0,str(H.parent/'B'));from Check import price
  M,d=price(L)
  if '--tier' in sys.argv:
   from Tier import tierprice,EDGES
   assert L==5000003;M=tierprice()
   for p,t,w in EDGES:d[t]+=32*w
 check({p:w for p,w in d.items() if w});covered=scan(M)
 assert set(range(759,764))<=set(covered)
