"""7,486 overlay: exploit paid common-cubic tariff with ordinary graph premiums.
The Euler linear s-adic demand stays mandatory, even when its exponent is >1.
"""
from pathlib import Path
from functools import cache
from math import gcd,prod
import sys,json
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path[:0]=[str(H),str(R/'FinalNight2400/PairSeven')];import Emitter as E7
from Verify import C,B,loadbook
p,e,s,t=E7.p,E7.e,E7.s,E7.t;G=E7.G;V=C.valuation
@cache
def maxpart(z,l,cap):
 if not cap or z%l==0:return 0
 os=ords(l);order=next((o for o in os if pow(z,o,l)==1),None)
 if order is None:return 0
 sh=0
 while order*l**(sh+1)<=8000:sh+=1
 if order==1:return min(sh,cap)
 return min(cap,sh+V(gcd(pow(z,order,l**cap)-1,l**cap),l))
@cache
def ords(l):return tuple(k for k in range(1,8001,2) if (l-1)%k==0)

def prove(i,j,d):
 rows=[(p,e),(s,i),(t,j)];st=C.State(rows);X,D=st.X,st.D;assert st.bad==(19,) and V(st.S,s)==1;cp=e-V(st.S,p);ct=j-V(st.S,t);T=s**(i-1);roots=d['roots'];edges=d['owners'];vs=set(roots)|{q for q,z in edges};assert all(q%4!=1 or (q+1)%T for q in vs);kids={q:[] for q in vs};
 for q,z in edges:kids[z].append(q)
 # Exponent-ten price and floor tenth-root rounding; use floor to ordinary units
 # instead of multiplying gigantic node values at tenth powers.
 @cache
 def prem(z,h):
  ma=p**maxpart(z,p,cp)*t**maxpart(z,t,ct);a=h+h%2;best=B+1;head=d['head']
  for _ in range(head):
   n=z**a
   if max(1,n//(ma*ma))>=best:break
   y=G(z,a);u=V(y,p);v=V(y,t)
   if y%19 and y%s and u<=cp and v<=ct:
    # M^2 >= M^(19/10), so this grants only a certified lower premium
    m=p**u*t**v;w=max(1,n//(m*m))*prod(prem(q,V(y,q)) for q in kids[z] if y%q==0);best=min(w,best)
   a+=2
  return min(best,max(1,z**a//(ma*ma)))
 bonus=prod(prem(z,V(D,z)) for z in roots);block=[]
 for z,h in rows:
  ds={1:z-1}
  for k in range(2,h+2):
   if (h+1)%k:continue
   y=(z**k-1)//prod(c for a,c in ds.items() if k%a==0);ds[k]=y
   for u in [p,s,t,*roots]:
    while y%u==0:y//=u
   if y>1:block.append((z,y))
 U=E7.basic();M=p**cp*t**ct
 # (X bonus Q)^10 M^19 > B^10 U m^19 iff Q^10/m^19 > that constant.
 # Also retain congruence for each root-stripped anonymous block.
 from fractions import Fraction
 pows=[p**u for u in range(cp+1)];tp=[t**v for v in range(ct+1)];K=M**19*(X*bonus)**10;L=B**10*U
 def outside(z,m,Q):
  if z<Q:return True
  if z//Q>=4*m:return False
  c=z*pow(Q,-1,4*m)%(4*m);return not(0<c<=z//Q and z%c==0)
 ff=C.Forest(st,roots,edges,d['head']);st.fixed_euler=True
 @cache
 def reserve(cut):
  @cache
  def node(z,h):
   a=h+h%2;best=B+1
   for _ in range(d['head']):
    n=z**a
    if n>=best:break
    y=G(z,a)
    if y%19:
     c=C.nonsupport(y,ff.U);v=n*(c if c<cut else 1)*prod(node(q,V(y,q)) for q in kids[z] if y%q==0);best=min(v,best)
    a+=2
   return min(best,z**a)
  return ff.base*prod(node(z,V(D,z)) for z in roots)
 for v,tv in enumerate(tp):
  # Direct price strictly decreases as p^u grows. Skip all excluded prefix u.
  lo=0;hi=cp+1
  while lo<hi:
   u=(lo+hi)//2;m=tv*pows[u];Q=2*T*m-1
   if K*Q**10>L*m**19:lo=u+1
   else:hi=u
  if lo>cp:continue
  for u in range(lo,cp+1):
   m=pows[u]*tv;T1=m*T;Q=2*T1-1;ext=all(z==s or z==p and u or z==t and v or outside(y,T1,Q) for z,y in block)
   if not ext:return False
   if X*D*Q>B:
    if u and v or all(z==s or z==p and u or z==t and v or y<Q for z,y in block):break
    continue
   cut=10**(20*((len(str(Q))-1)//20));F=reserve(cut)
   if F*Q<=B:return False
   if u and v:break # all future are external and F Q is nondecreasing
 return True
if __name__=='__main__':
 for file in sorted((H/'SevenTrees').glob('*.json'),key=lambda f:-json.loads(f.read_bytes())['floor']):
  d=json.loads(file.read_bytes());i,j=map(int,file.stem.split('-'))
  if d['floor']<2400 and prove(i,j,d):print('JOINT7',i,j,flush=True);(H/'SevenCandidates').mkdir(exist_ok=True);(H/'SevenCandidates'/file.name).write_text(json.dumps(d,separators=(',',':')))
