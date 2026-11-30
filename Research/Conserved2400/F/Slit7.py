"""Euclidean rotation-slit oracle for quadratic cyclotomic return to a deep Euler prime.
Exact interval counts; no LLL or discovery tables. Supports mixed cost cuts.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Low7 import *

def fl(n,m,a,b):
 # sum floor((a*x+b)/m), x=0..n-1; at each exchange count by integer lattice reciprocity.
 ans=0
 while True:
  if a>=m:q,a=divmod(a,m);ans+=q*n*(n-1)//2
  if b>=m:q,b=divmod(b,m);ans+=q*n
  y=a*n+b
  if y<m:return ans
  n,b=divmod(y,m);a,m=m,a

def nsmall(n,m,a,b,W):
 if W>=m-1:return n
 return n+fl(n,m,a,b)-fl(n,m,a,b+m-W-1)

def scan(s,*,three=False,inside=False,forest=False,locate=False,mult=0,premium=False,credit=142,recip=False,mlo=1,mhi=None):
 assert not (inside and three)
 Y=7**s;Q=2*mlo*Y-1;L=10**152 if three else 1;Z0=48 if three else 1
 if not three:
  d=dual();U=B**8*d.numerator;V=7**(906*8+23*(906-s))*d.denominator*(10**credit if premium else 1)
  K=1+nth(U//(V*Q),30);cnum=V*Q**16*2**8;cden=U*3**8
  while cnum>cden*7**(15*Z0):Z0+=1
 E=3*B//(2*X*A*Q**2);D=3*B//(2*X*A*C*L*Q**2)
 if inside:
  # r|A; pure color bound avoids double charging r. r²|N and Xqr² | N.
  D=7**(906-s);H=isqrt(B//(X*Q))
 else:H=isqrt(B//(X*A*C*L*Q))
 j=Z0;z=7**j;roots=[pow(i,z//7,z) for i in [2,4]];assert A%5==2 and X*Q*Q**4*A>B
 # if r|m then r>Y so XA q r² > X A Y^4. D does not need this lemma at all. Use E only if proven.
 ej=(not inside and X*A*Y**4>B);ct=0;keys=[];Wb=0
 while j<=min(906-s,254 if inside else 906) and z<=D and (j<3 or 7**(j-2)<=H):
  # target 7's exceptional Nielsen prime has even order, unlike r here. r<10^1000.
  assert H<10**1000
  maxr=H if three else min(H,z*K-1); P=min(z,Y);wcap=(B if inside else D//z)
  if inside and forest:
   F=10**160;maxr=min(maxr,isqrt(B//(X*F*Q)))
   if j>=140 or mult==1:maxr=min(maxr,B//(X*A*F*Q)) # r² not dividing A -> one extra r
   if mult==2:
    maxr=min(maxr,isqrt(A))
    if j>=140 or (18*A)**2+9*A*Q < Y*z*Q**2:maxr=0
   if X*A*F*Q>B:break
  if not maxr:
   roots=[pow(a,7,z*7) for a in roots];z*=7;j+=1;continue
  daynum=cnum if not three else 1
  if inside and premium and mult:
   # All other A-prime rows furnish their disjoint square-root premium. Round down only.
   for _ in range(3):
    rest=A//maxr**mult;tax=max(1,isqrt(rest),rest**8//7**(23*(906-s-j)));daynum=cnum*tax
    maxr=min(maxr,z*(1+nth(U//(V*Q*tax),30))-1)
  if ej:wcap=min(wcap,isqrt(E//z))
  if not three:wcap=min(wcap,nth(cden*z**15//daynum,15))
  for a in roots:
   step=(2 if three else 6);r=a+z*((1-a)%2 if three else (5-a)%6)
   if inside:
    zstep=step*z;v=(1-r)*pow(zstep//gcd(zstep,1814),-1,1814//gcd(zstep,1814)) if (1-r)%gcd(zstep,1814)==0 else None
    if v is None:continue
    h=gcd(zstep,1814);r+=zstep*((v//h)%(1814//h));step*=1814//h
   if r>maxr:continue
   n=(maxr-r)//(step*z)+1
   # refine by elementary q>=Q, hence w<=F(maxr)/(Q*7^j); conversely no r if F(maxr)<Q*7^j.
   W=min(wcap,(maxr*(maxr+1)+1)//(Q*z));
   if not W:continue
   u=(r*r+r+1)//z;b=(-u)%P;a1=(-step*(2*r+1))%P
   m=nsmall(n,P,a1,b,W);ct+=1
   if m and recip:
    from Reciprocal import hit_b
    low=max(r,isqrt((2*Q*z-1)//3)+1,10**7*z+1);high=maxr;bands=0;m=0
    # Split r by dyadic bands so the reciprocal interval is genuinely short.
    while low<=high:
     upper=min(2*low-1,high);first=max(0,(low-r+step*z-1)//(step*z));last=(upper-r)//(step*z)
     if first<=last:
      w0=min(W,(upper**2+upper+1)//(Q*z))
      if w0 and nsmall(last-first+1,P,a1,(b+a1*first)%P,w0) and hit_b(A,low,upper,z,P,a,mult,w0,nsmall):
       m+=1;break
     low=upper+1;bands+=1
   original_m=m
   if m and locate and W<=1000:
    # For fixed true odd w, the exact lifts mod 7^(s+j) determine r (or 1 residue family if classes exceed the size bound).
    m=0
    modfull=Y*z
    for ww in range(1,W+1,2):
     if gcd(ww,3*7*19)!=1:continue
     rr,ss,_=representatives(s,j,ww)
     for v0 in (rr,ss):
      # only the currently tested CRT lane; for N divisibility it suffices to keep all divisible residues
      imin=max(0,(r-v0+modfull-1)//modfull);imax=(maxr-v0)//modfull
      if imax-imin>1000:m+=1;continue
      for ii in range(imin,imax+1):
       zz=v0+ii*modfull
       if zz<r or (zz-r)%(step*z) or A%zz:continue
       if mult==2 and A%(zz*zz):continue
       if (zz*zz+zz+1)%(z*ww):continue
       qq=(zz*zz+zz+1)//(z*ww)
       if qq%4==1 and (qq+1)%Y==0 and pow(2,qq-1,qq)==1:m+=1
   keep=len(keys)
   if m:keys.append((j,n.bit_length(),W.bit_length(),m.bit_length(),m if m<1000 else -1))
   if W>1000 and original_m:assert len(keys)==keep+1 and m==original_m,'large slit lost'
   Wb=max(Wb,W.bit_length())
  roots=[pow(a,7,z*7) for a in roots];z*=7;j+=1
 return ct,keys,Wb
if __name__=='__main__':
 assert __debug__
 for m in (5,11,343):
  for n in (3,14,121):
   for a in (0,1,3,9):
    for b in (0,2,4):
     for W in (0,1,5,9,30):assert nsmall(n,m,a,b,W)==sum((a*i+b)%m<=W for i in range(n))
 for s in range(int(sys.argv[1]),int(sys.argv[2])+1):
  n,ss,w=scan(s,three='--three' in sys.argv,inside='--inside' in sys.argv,forest='--forest' in sys.argv,premium='--premium' in sys.argv,locate='--locate' in sys.argv,recip='--recip' in sys.argv,credit=(int(sys.argv[sys.argv.index('--credit')+1]) if '--credit' in sys.argv else 142),mult=(int(sys.argv[sys.argv.index('--mult')+1]) if '--mult' in sys.argv else 0));print(s,n,len(ss),ss[:1],ss[-1:],w,flush=True)
