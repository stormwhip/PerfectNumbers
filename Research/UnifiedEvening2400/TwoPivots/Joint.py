"""Two-target tariff and ordinary forest evaluated at the same allocations.
Only prime-book and branch inputs are supplied by a packet, not inequalities.
"""
from pathlib import Path
from functools import cache
from math import prod,gcd,isqrt
import runpy,sys,json,gzip,bisect
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(H));from Verify import C,old,p,e,s,t,G,B,loadbook
V=C.valuation
@cache
def loss():
 price=runpy.run_path(str(R/'FinalNight2400/Disjoint/Verify.py'))['price'];ds=tuple(sorted({a*b*c for a in [1,11] for b in [1,359] for c in [1,4877]}));assert gcd(19*9,s*(s-1)//2)==1 and 3**18>19**2 and 3**200>s**10 and (s-1)//2==11*359*4877
 U=price(s,95,10,ds)*price(p,e,2,(1,3,9));return (U.numerator+U.denominator-1)//U.denominator

@cache
def vpmax(z,l,cap):
 if z%l==0:return 0
 order=next((o for o in range(1,8001,2) if (l-1)%o==0 and pow(z,o,l)==1),None)
 if order is None:return 0
 shift=0
 while order*l**(shift+1)<=8000:shift+=1
 if order==1:return min(shift,cap)
 val=gcd(pow(z,order,l**cap)-1,l**cap) if cap else 1
 return min(cap,V(val,l)+shift)

def mdl(i,j,d,rows=None):
 if rows is None:rows=[(p,e),(s,i),(t,j)]
 assert rows[:3]==[(p,e),(s,i),(t,j)] and all(k%2==0 for z,k in rows)
 st=C.State(rows);X,D=st.X,st.D;cp=e-V(st.S,p);cs=i-V(st.S,s);T=t**(j-1);assert 0<=cp<=e and 0<=cs<=95 and V(st.S,t)==1 and not st.bad
 roots=d['roots'];edges=d['owners'];vs=set(roots)|{q for q,z in edges};assert all(q%4!=1 or (q+1)%T for q in vs);kids={z:[] for z in vs};
 for q,z in edges:kids[z].append(q)
 @cache
 def allnode(z,h):
  top=p**(2*vpmax(z,p,cp))*s**(10*vpmax(z,s,cs));best=B+1;f=h+h%2
  for _ in range(d['head']):
   n=z**f
   if max(1,n//top)>=best:break
   y=G(z,f);cp1=V(y,p);cs1=V(y,s)
   if cp1<=cp and cs1<=cs and y%t:
    v=max(1,n//(p**(2*cp1)*s**(10*cs1)))*prod(allnode(q,V(y,q)) for q in kids[z] if y%q==0);best=min(best,v)
   f+=2
  return min(best,max(1,z**f//top))
 premium=prod(allnode(z,V(D,z)) for z in roots); st.fixed_euler=True;ordinary=C.Forest(st,roots,edges,d['head']).lower()[0];base=X*p**(2*cp)*s**(10*cs)*premium; U=loss();
 # Split fixed emissions into prime-power root factors and remaining cyclotomic blocks.
 blocks=[]
 for z,h in rows:
  divs={1:z-1}
  for k in range(2,h+2):
   if (h+1)%k:continue
   u=(z**k-1)//prod(v for a,v in divs.items() if k%a==0);divs[k]=u
   for l in [*st.rows,*roots]:
    while u%l==0:u//=l
   if u>1:blocks.append((z,u))
 # possible q | D, q cannot be a named vertex. q might occur in stripped graph emission; do NOT multiply ordinary by q by default.
 def outside(Z,m,Q):
  if Z<Q:return True
  if Z//Q>=4*m:return False
  c=Z*pow(Q,-1,4*m)%(4*m);return not (0<c<=Z//Q and Z%c==0)
 # Forest with q-divisibility reservation: q^1 outside D/V, but possibly paid in anonymous output.
 # For each node if Q > its sigma (or > its anonymous remainder) the entire output can be retained, else drop that remainder. Tail bare as usual. A monotone floor in Q follows.
 ff=C.Forest(st,roots,edges,d['head']);baseF=ff.base
 @cache
 def reserve(cut):
  @cache
  def node(z,h):
   a=h+h%2;best=B+1
   for _ in range(d['head']):
    n=z**a
    if n>=best:break
    y=G(z,a);c=C.nonsupport(y,ff.U);v=n*(c if c<cut else 1)*prod(node(u,V(y,u)) for u in kids[z] if y%u==0);best=min(v,best);a+=2
   return min(best,z**a)
  return baseF*prod(node(z,V(D,z)) for z in roots)
 pp=[p**a for a in range(cp+1)];ss=[s**b for b in range(cs+1)];fails=[];stats=[0]*6
 # Power-of-two cut bucket increases monotonically. Precompute reserve at decimal thresholds with 40-digit spacing.
 for b,sb in enumerate(ss):
  for a,pa in enumerate(pp):
   m=T*sb*pa;Q=2*m-1;den=pa**2*sb**10
   if base*Q>B*U*den:stats[0]+=1;continue
   ext=all(z==t or z==p and a or z==s and b or outside(Z,m,Q) for z,Z in blocks)
   if not ext:fails.append((a,b,'IN'));break
   if X*D*Q>B:stats[1]+=1;continue
   cut=10**(20*((len(str(Q))-1)//20));F=reserve(cut)
   if F*Q>B:stats[2]+=1;continue
   # True q outside D: source y^h at some ordinary nonfixed row.
   # H caps y-adic overlap of D. For bound on paid powers of roots from D take full power.
   blockvals=[u for _,u in blocks]+[z**V(D,z) for z in roots];A=max((z*prod(gcd(z,k) for m2,k in enumerate(blockvals) if n2!=m2) for n2,z in enumerate(blockvals)),default=1)
   lim=3*B*A//(2*X*D*Q*Q);upper=0
   for v in range(cs-b+1):
    if ss[v]>lim:break
    u=min(cp-a,bisect.bisect_right(pp,lim//ss[v])-1);upper=max(upper,pp[u]*ss[v]**9)
   # removing any one named emitter may forfeit its premium and the entire descendant tree, so no graph premium in this price
   if 2*X*Q**2*p**(2*cp)*s**(10*cs)>3*B*U*den*upper:stats[3]+=1;continue
   fails.append((a,b,'EXT'));break
  if fails:break
 return not fails,stats,fails,len(str(premium))-1
if __name__=='__main__':
 for ij in json.loads((H/'Remaining.json').read_text()):
  i,j=ij;d=json.loads((H/'Trees'/f'{i}-{j}.json').read_bytes());
  if d['floor']>=2400:continue
  result=mdl(i,j,d);print(i,j,result,flush=True)
