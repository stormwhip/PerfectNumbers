"""Joint linear Euler/7 quadratic emitter, in or out of A, with real three-root surplus.
The mature independent slit code is used only for the integer arithmetic floor-sum oracle.
"""
from pathlib import Path
from functools import cache
from math import gcd,isqrt
import sys
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'F'));from Slit7 import nsmall
X=7**906;A=(7*X-1)//6;B=10**2400;C=10**7;L=10**220;K=10**111
@cache
def roots(t):
 m=7**t;return [pow(a,m//7,m) for a in (2,4)]

def bs(A,l,h,z,P,a,c,W):
 low=(A+h**c-1)//h**c;high=A//l**c
 if low>high:return False
 b=A*pow(pow(a,c,z),-1,z)%z;step=3628
 assert A%step==1
 b+=z*((1-b)*pow(z,-1,step)%step);b+=step*z*((low-b+step*z-1)//(step*z))
 if b>high:return False
 f=36*b*b-6*b+1;assert f%z==0
 g=36*b*b if c==1 else 12*b*(6*b-1);v=pow(g,-1,P);offs=(-f//z*v)%P;delta=(-(72*b-6)*step*v)%P
 return nsmall((high-b)//(step*z)+1,P,delta,offs,W)>0

def scan(s,c):
 # c=0 external or c=1,2 exact multiplicity; h=2 forces this globally for s>=116.
 assert 116<=s<=679 and c in (0,1,2)
 Y=7**s;Q=2*Y-1;out=[];cnt=0
 for j in range(130,min(906-s,254 if c else 906)+1):
  z=7**j;M=min(Y,z);kk=10**111*49**s
  # distinct A primes: at least 3; exclude two unnamed ones if c>=1, else three. Each has D>C^2.
  ext=2 if c else 3;rest=C**(2*ext)
  # q/49^s * r²/z² * rest * L <K; regroup other A mass (all excluded from L)
  H=isqrt(kk*z*z//(Q*rest*L));H=min(H,isqrt(B//(X*Q*L)));t=B//(X*A*Q*L)
  if c==0:H=min(H,isqrt(t//C))
  elif c==1:H=min(H,t,A//C**2)
  else:
   if j>=140 or (18*A)**2+9*A*Q < Y*z*Q**2:continue
   H=min(H,isqrt(A//C**2));
  for _ in range(3):
   if H<=0:break
   rest=max(rest,(A//max(1,H**c))//49**max(0,906-s-j));H=min(H,isqrt(kk*z*z//(Q*rest*L)))
  if H<=0:continue
  W=min((H*H+H+1)//(Q*z), (3*kk*z)//(2*Q*Q*L*rest));
  if W<=0:continue
  for a in roots(j):
   # An interior r has ord_r(7)=907 odd. By reciprocity and (r/7)=+1, r=1 mod4; thus 1 mod3628.
   step=3628 if c else 2;r=a+z*(((1-a)*pow(z,-1,step))%step);lo=max(r, isqrt((2*Q*z-1)//3)+1, C*z+1 if c else max(1,z//762));
   if lo>H:continue
   u=(r*r+r+1)//z;b=(-u)%M;d=(-step*(2*r+1))%M;hit=False
   first=max(0,(lo-r+step*z-1)//(step*z));last=(H-r)//(step*z)
   # Safe fast rejection before dyadic subdivision; same window and a superset of all its bands.
   if first>last or not nsmall(last-first+1,M,d,(b+d*first)%M,W):continue
   while lo<=H:
    hi=min(lo*2-1,H);m0=max(0,(lo-r+step*z-1)//(step*z));m1=(hi-r)//(step*z);w0=min(W,(hi*hi+hi+1)//(Q*z));cnt+=1
    if w0 and m1>=m0 and nsmall(m1-m0+1,M,d,(b+d*m0)%M,w0) and (not c or bs(A,lo,hi,z,M,a,c,w0)):
     hit=True;break
    lo=hi+1
   if hit:out.append(j);break
 return cnt,out
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires asserts')
 for c in (map(int,sys.argv[3:]) if len(sys.argv)>3 else range(3)):
  rows={s:scan(s,c)[1] for s in range(int(sys.argv[1]),int(sys.argv[2])+1)};live=[s for s in rows if rows[s]];print('h2 mult',c,'srange', (min(live),max(live)) if live else None,'pairs',sum(map(len,rows.values())),flush=True)
  if live:
   print('nonempty necessary cells',[(s,rows[s]) for s in live],flush=True)
   raise ValueError('Nonempty cells require another argument')
