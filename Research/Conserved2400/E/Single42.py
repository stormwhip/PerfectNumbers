"""7:12 singleton / v_Q=42, certified v173, v3: strong branch-local exact abundance. No forest."""
from pathlib import Path
import sys,math,json
sys.path.insert(0,str(Path(__file__).parent));from Quick import small,sig,prime,Fraction,prod
Q=16148168401;assert sig(7,12)==Q and prime(Q) and sig(Q,42)%173==0 and prime(173)
old={2:{4},6:{14,20,26,32,34,44,46,48,54},10:set()}
# Direct non-3 source rows already force some p. Distinct lower exponents may be rounded up jointly.
def certificate(pk,enabled=None):
 D=prod(sig(p,e) for p,e in pk);assert all(not e%2 for p,e in pk);K=[]
 for p in (small if enabled is None else enabled):
  if p in dict(pk) or D%p:continue
  v=0
  while D%p**(v+1)==0:v+=1
  K.append((p,v))
 a=Fraction(prod(sig(p,e) for p,e in pk),prod(p**e for p,e in pk));disc=Fraction(1)
 for p,v in K:
  e=v+v%2; w=Fraction(sig(p,e),p**e);a*=w
  h=v+(1-v)%4
  if p%4==1:disc=min(disc,Fraction(sig(p,h),p**h)/w)
 return a*disc>2
if __name__=='__main__':
 assert __debug__
 for j,lo,hi in [(2,2,828),(6,8,170),(10,2,698)]:
  wins=[]; direct=0; fonly=0
  for h in range(lo,hi+1,2):
   if h in old[j]:continue
   P=[(7,12),(Q,42),(173,j),(3,h)];raw=prod(sig(p,e) for p,e in P);X=prod(p**e for p,e in P);D=raw
   for p,e in P:
    while not D%p:D//=p
   if not raw%19 or any(not raw%p**(e+1) for p,e in P) or X*D>10**2400 or raw>2*X:continue
   direct+=1
   if certificate(P):wins.append(h)
  print('ROW',j,'direct',direct,'closed',wins,flush=True)
