"""All 12 third-coordinate domains: direct lcm reference vs rough square/emission and Euler backflow. Integer certificate."""
from pathlib import Path
from math import gcd,prod,isqrt
from functools import cache
import sys,json
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Arithmetic import B,S,val,prime,HIST,hs,RT,ps
from Root31Emit import lift
rtab=json.loads(HIST.read_bytes());prior={172,280};bad=7*11*19
@cache
def rough(h):
 rs=rtab.get(str(h),{'roots':[3]})['roots'];A=3*S(331,h);Z=A//prod(q**val(A,q) for q in rs);return A,Z,rs
@cache
def candidates(h):
 A,Z,rs=rough(h);p=max(rs);X=31**2*331**h;c=val(A,p);direct=[];tails=[]
 for sp in range(1+int(p%4==1 and gcd(p+1,bad)==1)):
  e=c+((1-c)%4 if sp else c%2);step=4 if sp else 2
  while X*(A//p**c)*p**e<=B:
   o=S(p,e)//(1+sp)
   if gcd(o,bad)==1 and val(o,31)<=2 and val(o,331)<h:
    a=o//(31**val(o,31)*331**val(o,331));D=A//p**c*a;L=X*p**e*D
    if L<=B:direct.append((e,L,D))
   e+=step
  tails.append([e,len(str(X*(A//p**c)*p**e))-1]);assert X*(A//p**c)*p**e>B
 return direct,tails
@cache
def primeparts(n):
 d={}
 for q in ps:
  if q*q>n or q>5000:break
  if n%q==0:k=val(n,q);d[q]=k;n//=q**k
 if n>1 and n<2**64 and prime(n):d[n]=1;n=1
 return d,n

def scale(h,e,D):
 A,Z,rs=rough(h);p=max(rs);known={q for q in rs if q!=p};# peel certified factors of Euler/ordinary third-row output
 y=S(p,e)//(1+e%2);small,r=primeparts(y);known|=small.keys();known-={31,331,p};qex=bool(e%2);H=1;odds=[]
 for q in known:
  m=val(D,q)
  if m%2:odds.append(q)
 ks=prod(odds);eligible=[q for q in odds if q%4==1 and gcd(q+1,bad)==1]
 # Every named ordinary, and at most one Euler among unknown candidates. If third row owns Euler, no free coupon.
 h0=ks if qex else min([ks]+[ks//q for q in eligible]);
 # Verify rough block distinct from remainder in D; if shared, do not charge parity for it. When non-square and not 1, odd support includes at least one rough prime >RT. If Z≡3 mod4, at least one ordinary odd support regardless of Euler.
 if Z>1 and gcd(D//Z,Z)==1 and gcd(ks,Z)==1 and isqrt(Z)**2!=Z:
  if qex or Z%4==3:h0*=RT+1
  else:h0=min(h0*(RT+1),ks)
 # Joint Euler backflow in third-row-locked case. Odd part of q+1 has ALREADY entered D: do NOT add it again. For named q eligible in ordinary-prefix case its outside part is fresh, but named costs remove the same coupon, merged through lcm. This price intentionally not added here.
 # Extra emit price from original distinct Z rows: h' outside {31,331,p} lower by all p-column at once. More effective merge: third row exact p excludes its own reimbursement; original Z costs emit into potential p^e, so worst entire p capacity/(v_p(fixed)) must be refunded. p^e outside Z so opportunity to directly charge max not multiply outside.
 em=max(1,isqrt(Z)//(2*31**2*p**(e-val(A,p))))
 return max(h0,em)
def run():
 res={}
 for h in hs:
  dom,tail=candidates(h);A,Z,rs=rough(h);p=max(rs);live=[];win=[];lo=None
  for e,L,D in dom:
   H=scale(h,e,D);n=L*H;lo=n if lo is None else min(lo,n)
   if n>B:win.append(e)
   else:live.append(e)
  res[str(h)]={'pivot':p,'direct':len(dom),'tail':tail,'win':sorted(win),'open':sorted(live),'floor':len(str(lo))-1};print(h,p,len(dom),len(win),len(live),len(str(lo))-1,flush=True)
 return res
if __name__=='__main__':
 assert __debug__;res=run();f=HERE/'Root31Subrows.json'
 if '--save' in sys.argv:f.write_text(json.dumps(res,indent=1)+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==res
