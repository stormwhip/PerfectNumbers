"""7^486: separate an actual emitter, retaining forced ordinary premiums on other branches."""
from pathlib import Path
import sys,json,gzip
from collections import defaultdict
from math import gcd,prod,isqrt
from functools import cache
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'JointFrontier2400/Agents/B'));from Seal import BASE,hints,loadbook,states,C,E,B,blocks,reserve,graph
from SevenJoint import maxpart
p,s,t=7,349667,1229048719
V=C.valuation
VS,ES,CERT=hints();_,prime=loadbook({'ecpp':CERT})
@cache
def sig(z,f):return (z**(f+1)-1)//(z-1)
@cache
def vm(z,f):
 a=sig(z,f);return V(a,p),V(a,t),a%19!=0 and a%s!=0
@cache
def state_rows():return {n:(r,l) for n,r,l in states(7) if n not in BASE}

def evalcell(n,extra=(),head=20,U=None):
 rows,T=state_rows()[n];rows=rows+list(extra);st=C.State(rows);X=st.X;S=st.S;D=st.D;assert not st.conflict and V(S,s)==1 and not st.fixed_euler
 rs,ed=graph(st,VS,ES,T);C.validate_forest(st,rs,ed,head,prime);kids=defaultdict(list)
 for z,b in ed:kids[b].append(z)
 labels=set(rs)|{a for a,b in ed};assert all(z%4!=1 or (z+1)%T for z in labels);cp=486-V(S,p);ct=st.rows[t]-V(S,t);M=p**cp*t**ct;U=E.basic() if U is None else U
 # For named emitter use capped price refund: incorporate the loss y^9 into integer rational discounted weight, no assumption of unique emitter.
 # Avoid exponentially small annihilation by performing at tenth power and scaling by a global cap M^9.
 @cache
 def paid(z,h):
  f=h+h%2;mx=p**maxpart(z,p,cp)*t**maxpart(z,t,ct);best=B+1;marked=(B+1)**10*M**9;cap=M**9
  for _ in range(head):
   y=sig(z,f);a,b,ok=vm(z,f)
   if ok and a<=cp and b<=ct:
    sup=p**a*t**b;base=max(1,z**f//sup**2);ch=[paid(j,V(y,j)) for j in kids[z] if y%j==0];tot=prod(x for x,w in ch);ordinary=base*tot;best=min(best,ordinary);marked=min(marked,tot**10*(M//sup)**9,*[(ordinary//x)**10*w for x,w in ch]);
   f+=2
   # 'marked at z' could be present at any later f, with y<=mx.
   if max(1,z**f//mx**2)>=best and marked<=(M//mx)**9 and marked<=max(1,z**f//mx**2)**10:break
  tail=max(1,z**f//mx**2);return min(best,tail),min(marked,(M//mx)**9,tail**10) # marked in descendant has scaled cost >=1
 rr=[paid(z,V(D,z)) for z in rs];P=prod(a for a,w in rr);W=min([(P//a)**10*w for a,w in rr],default=None)
 # Source fixed? Exclude on cyclotomic blocks. For all u in suffix, a proof at its first member is permanent.
 pool=prod(st.rows)*prod(labels);price=(X*P)**10*M**19;rhs=B**10*U;powp=[p**a for a in range(cp+1)];worst=None;weak=None
 for b in range(ct+1):
  tv=t**b;lo=0;hi=cp+1
  while lo<hi:
   a=(lo+hi)//2;m=powp[a]*tv;Q=2*T*m-1
   if price*Q**10>rhs*m**19:lo=a+1
   else:hi=a
  if lo>cp:continue
  a=lo;m=powp[a]*tv;Q=2*T*m-1
  # Fixed block exclusion; strip only named primes proved unequal to q, and fixed distinct ordinary bases.
  outside=all(reserve(z,f,pool,T*m)==strip_fixed(z,f,pool) for z,f in rows)
  # Both lower bounds in m are increasing: Q^20/m^10, Q^20/m^19.
  if outside:
   left=(2*X*Q**2)**10;den=3**10*U
   anon=left*P**10*(M//m)**10//den
   named=anon if W is None else left*W*M**10//(den*m**19)
   w=min(anon,named)
  else:w=0
  if worst is None or w<worst:worst=w;weak=(a,b,outside)
 return worst if worst is not None else (B+1)**10,weak,P,rs
@cache
def strip_fixed(z,f,pool):
 n=sig(z,f)
 while (g:=gcd(n,pool))>1:n//=g
 return n

def main():
 assert __debug__ and len(state_rows())==538;U=E.basic();out=[];names=sys.argv[1:] or list(state_rows());
 for n in names:
  w,coord,P,rs=evalcell(n,U=U);floor=(len(str(w))-1)//10 if w else -1;out.append((floor,n,coord,len(str(P))-1,w>B**10));print(n,floor,coord,flush=True) if w>B**10 or len(names)<10 else None
 out.sort(reverse=True);print(out[:50]);(H/'Ranking.json').write_text(json.dumps(out)) if len(names)==538 else None
if __name__=='__main__':
 sys.set_int_max_str_digits(0);main()
