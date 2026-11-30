"""Intact rough-block mass via emissions, including Euler inside the block. Uses Hensel roots, not Nielsen or primality of the cofactor."""
from pathlib import Path
import sys,json
from math import gcd,isqrt,prod
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Arithmetic import hs,HIST,S,val,prime,B
p=331
@cache
def lift(kmax):
 # Complete set of all 330 nonzero residues, tagged with exact order mod 331.
 rr=[]
 for y in range(1,p):
  o=next(i for i in range(1,331) if pow(y,i,p)==1);rr.append((y,o))
 out=[];m=p
 for k in range(1,kmax+1):
  out.append((m,rr));M=m*p
  rr=[(y+m*(-((pow(y,o,M)-1)//m)*pow(o*pow(y,o-1,p),-1,p)%p),o) for y,o in rr];m=M
 return out
def prove(h):
 d=json.loads(HIST.read_bytes());roots=d.get(str(h),{'roots':[3]})['roots'];assert all(prime(q) for q in roots);A=3*S(p,h);base=31**2*p**h*A;Z=A//prod(q**val(A,q) for q in roots);X=31**2*p**h; assert gcd(A,X)==1 and gcd(A//Z,Z)==1
 # For every z|Z prime, if ord o>1 and p^k|Phi_o(z), verify z>=p^k: strict deficits could ONLY be the least positive root modulo p^k.
 # We test all heights up to h-1 (one copy supplied by 31^2); ignore (order one) length-only and trivial candidate 1.
 n=0
 for m,rr in lift(max(hs)-1)[:h-1]:
  for y,o in rr:
   if o!=1 and y>1 and y<=Z and Z%y==0:raise ValueError(('deficit',h,y,m,o))
   n+=1
 # For e>=2, write p-adic supply from primitive m<=z and length J|e+1. As e even => e=2,J=1 or e>=4 and e/2-1 >= log_z(e+1) except e=4,z>=5 (all z>1e8). For e odd, only admissible e>=5 with e/2-1>=log_z(e+1). e=1 has no supply by reciprocity and z=1 mod4.
 # More precisely, if b<=h-1, truncated primitive cap m=p^min(v_p(z^o-1),b). LTE ord>1: p^b<=m*(e+1); order one: p^b|(e+1). Since z>=1e8, z^(e/2)>=m*(e+1) when e>=4. For e=2, J=1. Hence z^e/p^b >= z^(c/2) (c<=e).
 # Full product over Z emissions could contain an Euler odd once: cut by 2 even if not. Remove 31^2 (total capacity), not once per source. Distinct sigma rows at these primes have product of odd parts, divided by fixed supports, | H.
 em=isqrt(Z)//(2*31**2);return {'h':h,'roots_tested':n,'Zdigits':len(str(Z)),'mass_floor':len(str(base*max(1,em)))-1}
if __name__=='__main__':
 assert __debug__; rows=[prove(h) for h in hs];print(rows);f=HERE/'Root31Emit.json'
 if '--save' in sys.argv:f.write_text(json.dumps(rows,indent=1)+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==rows
