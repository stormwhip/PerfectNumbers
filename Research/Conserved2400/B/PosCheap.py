"""Positive-five joint lower: exact 5 row, inexpensive certified child forest and abundancy for other small primes, no pretending the 5-exponent is bounded below and exact simultaneously."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from PosSupport import *
from AbEndpoint import lo,hi,NAT

def model(d,cell,lam=1000,top=200):
 C=pos[cell];F=3*bad*prod(C['absent_extra']);S=(5**(d+1)-1)//4;roots=list(C['present']);assert gcd(S,F)==1 and 5 in roots
 nz=parents(d,cell).copy(); opt=[p for p in sieve(top) if p>5 and F%p and p not in roots and p not in fact5(d)];roots+=opt;o=set(opt);ch=defaultdict(list);new=defaultdict(list);live=set(roots);todo=list(roots)
 for t,p in nz.items():
  if t not in live:ch[p].append(t)
 while todo:
  p=todo.pop()
  for t in ch[p]:
   if t>=Q or F%t==0 or not A%t or not prime(t):continue
   assert t not in live;live.add(t);todo.append(t);new[p].append(t)
 # zero supply of 3 valid; all others including 5 can emit, but 5 fully in the input fee and fixed below separately.
 P=prod(live)*A;std=[p for p in sieve(3000) if p>5 and F%p];prodstd=prod(std);lf=lambda p:lam*(hi(p)-lo(p-1));cut=2*lo(3000);keep=cut-lf(3000);assert keep>0 and 3*X/Q<2
 @cache
 def h0(p):
  h=2
  while gcd((p**(h+1)-1)//(p-1),F)>1:h+=2
  return h
 def refund(p):return max(0,lf(p)-h0(p)*lo(p)) if p<3000 else 0
 disc=sum(refund(p) for p in std);req={p:h0(p) for p in set(C['present'])|set(fact5(d)) if p!=5};req[5]=d
 def abund(l):return prod((p**(h+1)-1) for p,h in l.items())*(W-1)>=4*X*prod((p-1)*p**h for p,h in l.items())
 if abund(req):return 2700
 @cache
 def visit(p,k):
  h=d if p==5 else max(2,k+k%2);best=900*hi(10);de=0 if p==5 else refund(p)-lf(p);x=p**h
  while h*lo(p)+de<best:
   n=(x*p-1)//(p-1)
   if gcd(n,F)==1:
    cs=[];rs={**req,p:max(req.get(p,0),h)}
    for t in new[p]:
     e=0;vv=n
     while vv%t==0:e+=1;vv//=t
     if e:cs.append((t,e));rs[t]=max(h0(t),e+e%2,rs.get(t,0))
    if not abund(rs):
     v=h*lo(p)+de;u=n
     while (g:=gcd(u,P))>1:u//=g
     if gcd(u,prodstd)>1:
      for t in std:
       if u%t:continue
       e=0
       while u%t==0:e+=1;u//=t
       v+=e*max(0,lo(t)-(lf(t)+h0(t)-1)//h0(t))
     if u<Q:v+=lo(u)*keep//cut
     for t,e in cs:
      if v>=best:break
      v+=visit(t,e)
     best=min(best,v)
   if p==5:break
   h+=2;x*=p*p
  return best
 base=X*Q*max(A*R,2*Q//3,Q*X*A//(max(W,Q)*7));need=lo(16)-hi(15)-1000
 return (lo(base)+sum(min(refund(p),visit(p,1)) if p in o else visit(p,1) for p in roots)+lam*need-disc)//hi(10)
if __name__=='__main__':
 d,l,t,*cells=map(int,sys.argv[1:]);
 for i in cells:print('positive',d,l,t,i,model(d,i,l,t),flush=True)
