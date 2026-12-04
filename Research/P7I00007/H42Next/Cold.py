"""Alternate bottom-up h42 subtotal replay; omits Solve.py, Verify.py, Result.json and search."""
import sys,json
from pathlib import Path
from math import gcd,prod,isqrt
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parents[1]/'ProofTreeV22'));from BigPrime import prime64,certify_ecpp
p=4534166740403;t=864044859804315043;y=178531;B=10**2400
@cache
def S(z,k):return (z**(k+1)-1)//(z-1)
X=7**18*p**42;D=419*S(p,42);J=json.loads((H/'Packet.json').read_bytes());candidates={3,5,419,t};pool={}
@cache
def ptest(c):
 if c<2**64:return prime64(c)
 if str(c) in J['ecpp']:return certify_ecpp(c,J['ecpp'][str(c)])
 rows=J['pock'][str(c)];F=prod(a**e for a,e,b in rows)
 return (c-1)%F==0 and F*F>c and len({q for q,e,b in rows})==len(rows) and all(1<q<c and e>0 and ptest(q) and pow(b,c-1,c)==1 and gcd(c,pow(b,(c-1)//q,c)-1)==1 for q,e,b in rows)
for k,cs in J['memo'].items():
 z,e=map(int,k.split());pool.setdefault(z,set()).update(cs);candidates.update(cs)
for c,z in J['edges']:pool.setdefault(z,set()).add(c);candidates.add(c)
assert all(ptest(z) and z not in (2,7,p,19) and z<2*p**32-1 for z in candidates)
@cache
def state(E,ban):
 exact={7:18,p:42}|dict(E);Xf=prod(z**e for z,e in exact.items());s=prod(S(z,e) for z,e in E);deb=D*s
 if gcd(deb,ban)>1 or any(deb%z**(e+1)==0 for z,e in exact.items()):return None
 rem=deb//gcd(deb,Xf);direct=sorted(q for q in candidates if q not in exact and rem%q==0);mins={}
 for q in direct:
  v=0
  while rem%q==0:v+=1;rem//=q
  mins[q]=max(2,v+(v&1))
 used=set(direct);kids={};order=direct[:]
 def attach(z,q):
  if z not in used or q in exact or q in used or rem%q==0 or ban%q==0:return False
  kids.setdefault(z,[]).append(q);used.add(q);order.append(q);return True
 for q,z in J['edges']:attach(z,q)
 work=sorted(used,reverse=True)
 while work:
  z=work.pop()
  for q in sorted(pool.get(z,[])):
   if attach(z,q):work.append(q)
 return Xf,s,rem,direct,mins,order,kids,deb,exact
@cache
def value(i,E,ban,net):
 st=state(E,ban)
 if st is None:return B+1
 Xf,s,rem,roots,lim,order,kids,deb,exact=st;V=p**i;Q=2*V-1
 def safe(n):
  k=(-n)%V or V
  if k>n//Q:return True
  # All possible positive quotients are k+jV. If n<Q*V only k can occur.
  return n<Q*V and (n%k!=0 or (n//k)%4!=1)
 if not net:assert all(pow(z,247,p)!=1 for z in order)
 mn={};sup=Xf*rem*prod(order)*2
 @cache
 def strip(a):
  g=gcd(a,sup)
  while g!=1:a//=g;g=gcd(a,sup)
  return a
 for z in reversed(order):
  e=lim.get(z,2);v=z**e;s0=S(z,e);best=B+1
  while v<best:
   if gcd(s0,ban)==1 and all((deb*s0)%q**(k+1)!=0 for q,k in exact.items()):
    c=v*prod(mn[q] for q in kids.get(z,[]) if s0%q==0)
    if net and c<best:
     z0=strip(s0)
     if safe(z0):c*=z0
    best=min(best,c)
   v*=z*z;s0=s0*z*z+z+1
  mn[z]=best
 m=prod(mn[z] for z in roots);return Xf*m*(Q if not net else Q*rem if safe(s) else max(Q,rem))
def run():
 assert __debug__ and D%t==0 and D%(t*t)!=0 and (7**19-1)//6==419*p
 sys.path.insert(0,str(H.parent));import Windows
 w=Windows.calculate()['42'];assert w['windows']=={str(i):[1] for i in range(32,42)}
 assert S(7,18)*S(3,2)*S(5,2)>2*7**18*3**2*5**2
 for i in (32,33,34):assert value(i,(),19,False)*p**(12*(41-i))*w['U_denominator']>B*w['U_numerator']
 q=2*p**35-1;assert gcd(D,X*t**42)==t and X*q*(D//t)*t**50>B
 sd=D*S(t,10);f=X*t**10;rem=sd//gcd(sd,f);assert gcd(rem,f)==1 and rem%y==0 and rem%y**2 and S(t,10)<q and f*q*(rem//y)*y**104>B
 opened=[]
 for i in range(35,42):
  for k in range(2,50,2):
   E=((t,k),)
   if value(i,E,19,True)>B:continue
   for bn in (57,95):
    if value(i,E,bn,True)>B:continue
    assert k==10 and i==35
    for g in range(2,104,2):
     if value(i,E+((y,g),),bn,True)<=B:opened.append((i,k,g,bn))
 assert opened==[(35,10,16,57),(35,10,16,95)];C=S(y,16)
 assert C%17 and gcd(C,y-1)==1 and isqrt(C)**2!=C and C<q
 assert not any(C%(34*a+1)==0 for a in range(1,(10**8-1)//34+1))
 for i,k,g,bn in opened:
  E=((t,k),(y,g));Xf,s,rem,rt,m,order,*_=state(E,bn);assert rem%C==0 and gcd(C,Xf*(rem//C)*prod(order))==1
  assert value(i,E,bn,True)*10**8>B
 print('Independent h42: i=32..41 closed; marginal',opened,'parity improvement >10^8')
if __name__=='__main__':run()
