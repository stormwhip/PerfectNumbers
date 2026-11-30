"""Return ALL odd output at UNACTIVATED named labels with a sparse active-label budget dynamic program. Inactive named columns are genuine ordinary forced targets if a source emits them, so their output can be charged so long as they weren't paid as true activated input. No graph completeness assumption."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Indiv import *

def ghost(n,mode,selected,mask=None,extra=(),head=24):
 rr,T=state_rows()[n];pres=[] if mask is None else [z for j,z in enumerate(SM) if mask>>j&1];ab=[] if mask is None else [z for z in SM if z not in pres];st=C.State(rr+list(extra),present=pres,absent=ab)
 if st.conflict:return B+1
 vs,es,ck=graphmode(mode);roots,_=graph(st,vs,es,T);roots=sorted((set(roots)|set(pres))-set(st.rows));ban=set(st.rows)|set(st.bad);adj=defaultdict(list);kids=defaultdict(list)
 for a,b in es:
  if a not in ban and b not in ban:adj[b].append(a)
 q=roots[:];seen=set(q);ed=[]
 for b in q:
  for a in adj[b]:
   if a not in seen:seen.add(a);q.append(a);ed.append((a,b));kids[b].append(a)
 C.validate_forest(st,roots,ed,head,ck);assert all(z%4!=1 or (z+1)%T for z in seen);pool=prod(seen)*prod(st.rows);h0={r:max(1,V(st.D,r)) for r in roots};A=st.S*prod(sig(z,h+h%2) for z,h in h0.items());D=st.X*prod(z**(h+h%2) for z,h in h0.items())
 if A>2*D:return B+1
 c=486-V(st.S,p);d=st.rows[t]-V(st.S,t);drop=set(selected)&seen;assert drop.isdisjoint(roots)
 # For each proposed inactive/active mask, remove selected inactive vertices' entire conditional subtree if their owner actually activates them (reject this possibility); all other row emissions towards this vertex can be kept. No selected inactive vertex's own input/descendants assumed by this forest.
 free=prod(drop);weak=None
 for bits in range(1<<len(drop)):
  inactive=[z for j,z in enumerate(sorted(drop)) if bits>>j&1];active=set(drop)-set(inactive);flag={z:1<<i for i,z in enumerate(sorted(active))};full=(1<<len(active))-1;off=set(inactive);pool1=pool//prod(off)
  def merge(x,y):
   res={}
   for a,A0 in x.items():
    for b,B0 in y.items():
     k=a|b;v=min(B+1,A0*B0);res[k]=min(res.get(k,B+1),v)
   return res
  @cache
  def node(z,h):
   f=h+h%2;best={};allf=flag.get(z,0);pw=z**f
   for _ in range(head):
    y=sig(z,f);u,v,ok=vm(z,f)
    if ok and u<=c and v<=d and all(y%a for a in st.bad):
     ch=[(j,V(y,j)) for j in kids[z] if y%j==0];num=A*y;den=D*pw
     if z in h0:g=h0[z]+h0[z]%2;num*=z**g;den*=sig(z,g)
     for j,k in ch:g=k+k%2;num*=sig(j,g);den*=j**g
     if num<=2*den and not any(j in off for j,k in ch):
      tab={allf:min(B+1,pw*strip_block(y,pool1))}
      for j,k in ch:tab=merge(tab,node(j,k))
      for key,cost in tab.items():best[key]=min(cost,best.get(key,B+1))
    f+=2;pw*=z*z
    if pw>B:break
   # Unknown even exponent tail can activate ANY selected set in descendants, so by inserting EVERY mask with the next bare power we weaken, never falsely exclude. Includes masks impossible if a selected label lives outside the subtree.
   for m in range(full+1):best[m]=min(best.get(m,B+1),pw)
   return best
  tab={0:st.X*prod(strip_block(sig(z,f),pool1) for z,f in st.rows.items())}
  for z in roots:tab=merge(tab,node(z,h0[z]))
  w=tab.get(full,B+1);weak=min(weak,w) if weak is not None else w
 return weak
