"""Second-return ledger for fixed sources including large anonymous block: mod constrained leakage. Stdlib exact."""
from pathlib import Path
import sys,json
from math import prod,gcd,isqrt
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Emit import lift
from Root31Arithmetic import hs,HIST,S,val,prime,RT,B
# Uniform credit even for large repeated valuations in Z: min distinct bases given a same-base r^c||Z. If c=1 the even ordinary row has e>=2 and net at least r (not sqrt(r)); if c>=2 and c odd then e>=c+1, same. Remaining worst is c even with e=c and positive 331 return.
# Only high-multiplicity returning squares can incur a deficit. Show that r^2|Z, primitive level u, and r small enough for deficit are impossible by AP divisor/quotient. Then for all actual r^c|Z net >= r^(lambda*c) uniformly with lambda>1/2.
def iroot(n,k):
 if k==1 or n<=1:return n
 x=1<<((n.bit_length()+k-1)//k)
 while True:
  y=((k-1)*x+n//x**(k-1))//k
  if y>=x:return x
  x=y
def ap(Z,r,m,hi,cap):
 lo=RT+1+(r-(RT+1))%m
 if lo>hi:return True,0
 # r^2 | Z; use known lower bound remaining cofactor>=1. Residue of Z/r^2 mod m is fixed. All possible cofactor values in interval reviewed if cheaper.
 a=(Z+hi**2-1)//hi**2;b=Z//lo**2;f=Z*pow(r*r,-1,m)%m;k=a+(f-a)%m
 if max(0,(b-k)//m+1)<(hi-lo)//m+1:
  n=max(0,(b-k)//m+1)
  if n>cap:return False,n
  for z in range(k,b+1,m):
   if Z%z==0:
    y=isqrt(Z//z)
    if y*y*z==Z and y%m==r and lo<=y<=hi:return False,n
 else:
  n=(hi-lo)//m+1
  if n>cap:return False,n
  for y in range(lo,hi+1,m):
   if Z%(y*y)==0:return False,n
 return True,n
@cache
def cure(h,den,num):
 d=json.loads(HIST.read_bytes());roots=d.get(str(h),{'roots':[3]})['roots'];A=3*S(331,h);Z=A//prod(q**val(A,q) for q in roots);ell=h+1;bmax=h-1;zmax=isqrt(Z);tested=0;fails=[]
 # For o>1 primitive excess only. To obtain Z^(num/den) we need z^((den-num)e/den) >= 331^v * (penalty from LTE), for z^c with c even. Other cases e>=c+1 already cover 331^v<=z * (e+1) when e not minimally o-1. For conservative guarantee require same bound for all e>=2 at repeated r; singleton z at e=1 covered separately.
 for m,rr in lift(max(hs)-1)[:bmax]:
  for y,o in rr:
   if o==1:continue
   # o even: Euler only. If z|Z and Euler, 331 QR(z) and reciprocity imply ord_331(z) odd, since group order 330=2*165. Thus even order is impossible for any true emitter at such a prime.
   if o%2==0:continue
   e0=o-1
   # For ordinary actual e with o |e+1, e=e0 or e=e0+k*o, and LTE extra requires e+1>=331*o. At minimum e0, length has no 331 factor. It suffices to test at e0; any additional 331^t|e+1 uses at least t*330 spare exponents.
   a=(den-num)*e0;g=gcd(a,den);a//=g;b=den//g
   if (RT.bit_length()-1)*a>=m.bit_length()*b:continue
   if (RT+1)**a>=m**b:continue
   M=2*ell*m;u=1+2*ell*((y-1)*pow(2*ell,-1,m)%m)
   lo=RT+1+(u-RT-1)%M
   if lo>zmax or (lo.bit_length()-1)*a>=m.bit_length()*b or lo**a>=m**b:continue
   hi=min(zmax,iroot(m**b-1,a))
   ok,n=ap(Z,u,M,hi,25000);tested+=n if ok else 0
   if not ok:fails.append((m,o,n));break
  if fails:break
 return Z,tested,fails
def run(den,num):
 res=[]
 for h in hs:
  Z,n,fail=cure(h,den,num);z=(31**2*331**h*3*S(331,h))**den*Z**num//(2*31**2)**den;fl=(len(str(z))-1)//den
  print(h,'ok',not fail,'checks',n,'floor',fl,'fail',str(fail)[:100],flush=True);res.append({'h':h,'ok':not fail,'checks':n,'floor':fl if not fail else None,'failed_height':None if not fail else [str(fail[0][0]),*fail[0][1:]]})
 return res
if __name__=='__main__':
 assert __debug__;den,num=map(int,sys.argv[1:3]);o=run(den,num);f=HERE/f'Root31Coupled{den}_{num}.json'
 if '--save' in sys.argv:f.write_text(json.dumps(o,indent=1)+'\n',encoding='utf8')
 elif '--verify' in sys.argv:assert json.loads(f.read_bytes())==o
