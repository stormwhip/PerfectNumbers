"""12-fiber ordered block square, Euler backflow, EMIT and small ordinary input. Integer replay."""
from math import prod,gcd,isqrt
from fractions import Fraction as F
from functools import cache
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;R=HERE.parents[1]; HIST=R/'AstraFinalAfternoon2400'/'Overnight31Two'/'ResidualTable.json';hs=(4,6,130,150,172,178,192,222,240,250,280,282);T=10**6;RT=10**8;B=10**2400
S=lambda p,e:(p**(e+1)-1)//(p-1)
def val(n,t):
 k=0
 while n%t==0:n//=t;k+=1
 return k
def part(n,t):
 while (d:=gcd(n,t))!=1:n//=d
 return n
def primes(n):
 a=bytearray(b'\1')*(n+1);a[:2]=b'\0\0'
 for p in range(2,isqrt(n)+1):
  if a[p]:a[p*p::p]=bytes((n-p*p)//p+1)
 return [i for i in range(2,n+1) if a[i]]
ps=primes(T);bad={7,11,19};fixed={31,331};wtab=__import__('collections').defaultdict(list)
@cache
def prime(n):
 if n>=2**64 or n<2:raise ValueError(n)
 if n in (2,3):return True
 if not n%2:return False
 d=n-1;s=0
 while not d%2:d//=2;s+=1
 return all(not a%n or pow(a,d,n)==1 or any(pow(a,d<<k,n)==n-1 for k in range(s)) for a in (2,325,9375,28178,450775,9780504,1795265022))
@cache
def children(r,e):
 z=S(r,e);y=z//(2 if e%2 else 1);out={}
 for p in ps:
  if p*p>y or p>5000:break
  if y%p==0:k=val(y,p);y//=p**k;out[p]=k
 if 1<y<=T and prime(y):out[y]=1
 return out,F(z,r**e)
def tax(K):
 # Uniform bound for all h: move fixed 331 component to asymptotic upper bound; over-abundance uses conservative minimum at h=4.
 # q is permitted small, charged at true odd input, at most once. Unknown big bases <=400, complement tail ≤T/(T-400).
 cap=10**K;tail=F(T,T-400);assert T**400==B
 nodes=0
 def dfs(used,need,mass,ab,minimum,locked):
  nonlocal nodes
  nodes+=1
  if ab*F(S(31,2),31**2)*F(S(331,4),331**4)>=2:return
  if any(d in bad or (d not in fixed|used.keys() and d<minimum) or (d in used and need[d]>used[d]) for d in need):return
  if need.get(31,0)>2:return
  pending=need.keys()-fixed-used.keys()
  if pending:rs=(max(pending),);force=True
  else:rs=ps[1:];force=False
  for r in rs:
   if not force:
    if r<minimum or r in fixed|bad or r in used:continue
    j=0;v=mass*r*r
    while v<=cap:j+=1;v*=r*r
    if ab*F(S(31,2),31**2)*F(331,330)*tail*F(r,r-1)**(j+(not locked))<2:return
   c=need.get(r,1);starts=[(c+c%2,2)]
   if not locked and r%4==1:starts.append((c+(1-c)%4,4))
   for e,step in starts:
    while mass*r**e<=cap:
     ds,f=children(r,e);nn=need.copy();uu=used|{r:e}
     for d,k in ds.items():nn[d]=nn.get(d,0)+k
     dfs(uu,nn,mass*r**e,ab*f,minimum if force else r+1,locked or e%2);e+=step
  if not force:
   # No missing future small prime remains: all primes <=T are listed.
   assert ab*F(S(31,2),31**2)*F(331,330)*tail<2
 dfs({}, {3:1},1,F(1),3,False);return nodes
M=10**6
@cache
def unit(t):return t
# Return a lower bound on the unknown outside part of (q+1)/2, if q divides a specific unsplit block.
def retcut(Z,l,h,cut=M):
 # t=31^i331^j; for q | Z, q=1 mod l. Thus t*m=1 mod l; check all m<cut. Inverse cofactor k=Z/q = -Z (mod 2t).
 best=cut
 for j in range(h):
  for i in range(3):
   t=31**i*331**j;mod=2*t
   if mod>=Z+2:continue
   if gcd(t,l)>1:continue
   first=pow(t,-1,l);first+=l*(not first%2);lo=max(1,(RT+1+mod-1)//mod);x=first+2*l*max(0,(lo-first+2*l-1)//(2*l));hi=min(best-1,(Z+1)//mod)
   if x>hi:continue
   # Emit cofactor side when cheaper. q=mod*m-1 with prime q possibly equal Z; no primality needed to retain.
   cmax=Z//(mod*x-1);cmin=(Z+mod*hi-2)//(mod*hi-1);step=mod*2*l;u=(mod*first-1)%step
   if gcd(u,step)!=1:raise ValueError(u)
   cq=Z*pow(u,-1,step)%step;c=cmin+(cq-cmin)%step
   if (cmax-c)//step<(hi-x)//(2*l):
    for k in range(c,cmax+1,step):
     if Z%k==0:
      q=Z//k;m=(q+1)//mod
      if x<=m<=hi and q==mod*m-1 and q%4==1:best=min(best,m)
   else:
    for m in range(x,hi+1,2*l):
     q=mod*m-1
     if q%4==1 and Z%q==0:best=min(best,m);break
 return best
def arithmetic(h,K):
 d=json.loads(HIST.read_bytes());roots=d.get(str(h),{'roots':[3]})['roots'];assert all(prime(p) for p in roots) and prime(h+1)
 X=31**2*331**h;phi=S(331,h);A=3*phi;known={p:val(A,p) for p in roots};Z=A//prod(p**v for p,v in known.items());assert gcd(X,A)==1 and gcd(Z,A//Z)==1
 # all nonexceptional factors of Phi_(h+1)(331) are 1 mod 2(h+1); test roughness with one product accumulated in blocks. Exceptional index itself tested.
 l=h+1;assert Z%l!=0 or l in known # all occurrences of l stripped
 if Z>1:
  assert Z%l and isqrt(Z)**2!=Z
  for n in range(1,(RT-1)//(2*l)+1):assert Z%(1+2*l*n)!=0
 odd=[p for p,v in known.items() if v%2];D=prod(odd);rough=(RT+1 if Z>1 else 1)
 cases={'other':D*rough};lc=__import__('math').lcm
 for q in odd:
  if q%4!=1 or gcd(q+1,7*11*19)>1:continue
  m=part((q+1)//2,31*331);cases[str(q)]=max(lc(D//q,m),D//q*rough)
 if Z>1 and Z%4==1:cases['inside']=max(D,retcut(Z,l,h))
 if Z>1 and Z%4==3:cases['inside']=max(D*rough,retcut(Z,l,h)) # 3mod4 divisor requires ordinary even when q in this block
 joint=min(cases.values());H=10**K//prod(p**v for p,v in known.items() if p<=T) # disjoint small tax: ceil integral below
 denom=prod(p**v for p,v in known.items() if p<=T);taxH=10**K//denom+1
 # all ordinary sources r|known or |Z emit; collect each distinct forced base once, under one Euler coupon. Fix only first two rows; 31^2 and 331^(h-1) are maximal absorbers for all new output together.
 rr=roots; cap31=31**2; cap331=331**(h-1);sm=math_emit(rr,known,Z,h);em=sm
 H=max(joint,taxH,em);return {'h':h,'prefix':len(str(X*A))-1,'joint_H':joint,'tax_H':taxH,'emitter_H':em,'strict_floor':len(str(X*A*H))-1,'Zdigits':len(str(Z)),'coupon_cases':cases}
def math_emit(roots,known,Z,h):
 # For each named emitter pick its true exponent. Its output after stripping fixed columns may share any factor of A: it is from a DISTINCT row and always divides H. At r itself we may also add unpaid true exponent because r cannot divide own output; do not multiply independent exact rows using this base rebate.
 stock=31*331;maxv=1
 for r in roots:
  best=10**2400; c=known[r]
  for sp in range(1+int(r%4==1 and gcd(r+1,7*11*19)==1)):
   e=c+((1-c)%4 if sp else c%2);step=4 if sp else 2
   while r**(e-c)<best:
    y=S(r,e)//(1+sp)
    if gcd(y,7*11*19)==1 and val(y,31)<=2 and val(y,331)<h:best=min(best,r**(e-c)*part(y,stock))
    e+=step
  maxv=max(maxv,best)
 return maxv
if __name__=='__main__':
 assert __debug__;K=int(sys.argv[1]) if len(sys.argv)>1 else 28;nodes=tax(K);print('tax nodes',nodes,flush=True);rows=[arithmetic(h,K) for h in hs];print([(r['h'],r['strict_floor']) for r in rows]);obj={'K':K,'nodes':nodes,'rows':rows};f=HERE/'Root31Arithmetic.json'
 if '--save' in sys.argv:f.write_text(json.dumps(obj,indent=1)+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==obj
