"""Independent last-230-mask9 proof: forest recurrence with fraction-free conservative inequalities.
Use only the frozen graph/hints and prime checker, not PA. No standalone sizes from archived results.
"""
import sys
from math import prod,gcd
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'C/Phase2'))
from EmitGraph import emitgraph
from Support import state_rows,graph,C,B,sig,strip_block,V

def solve(present,absent):
 rows,T=state_rows()['2,30'];st=C.State(rows,present=present,absent=absent);assert not st.conflict and len(dict(rows))==len(rows) and all(e%2==0 for p,e in rows)
 vs,edges,prime=emitgraph(23,'special');rs,_=graph(st,vs,edges,T);roots=sorted((set(rs)|set(present))-set(st.rows));assert not(set(roots)&set(st.rows));adj={}
 for child,parent in edges:
  if child not in st.rows and child not in st.bad and parent not in st.rows and parent not in st.bad:adj.setdefault(parent,[]).append(child)
 frontier=roots.copy();visited=set(frontier);ed=[];children={}
 for par in frontier:
  children[par]=[]
  for ch in adj.get(par,[]):
   if ch in visited:continue
   visited.add(ch);ed.append((ch,par));children[par].append(ch);frontier.append(ch)
 C.validate_forest(st,roots,ed,128,prime);assert all(p%4!=1 or (p+1)%T for p in visited)
 pool=prod(st.rows)*prod(visited);h0={p:max(1,V(st.S,p)) for p in roots};e0={p:h+(h%2) for p,h in h0.items()};a0=st.S*prod(sig(p,e) for p,e in e0.items());b0=st.X*prod(p**e for p,e in e0.items());
 cap7=486-V(st.S,7);capt=30-V(st.S,1229048719);assert V(st.S,349667)==1
 @cache
 def row(p,e):
  out=sig(p,e)
  if any(out%w==0 for w in (*st.bad,349667)) or out%7**(cap7+1)==0 or out%1229048719**(capt+1)==0:return None
  # All target powers are ordinary, so round each actual child exponent up to even.
  ch=[(v,j+(j%2)) for v in children[p] if (j:=V(out,v))];return strip_block(out,pool),ch,out
 def ev(p,e0,a,b,dep):
  if a>2*b:return B+1
  # Replacing this minimum term; no division until normalization, even after coarse flooring in our implementation.
  aa=a*p**e0;bb=b*sig(p,e0);peak=B+1;e=e0
  for it in range(128):
   power=p**e
   if power>=peak:break
   v=row(p,e)
   if v:
    extra,ch,sigma=v;top=aa*sigma*prod(sig(t,h) for t,h in ch);bot=bb*power*prod(t**h for t,h in ch)
    if top<=2*bot:
     value=power*extra
     if value<peak:
      if dep>0:top,bot=top*100000//bot,100000
      else:g=gcd(top,bot);top//=g;bot//=g
      for t,h in ch:
       value*=ev(t,h,top,bot,dep+1)
       if value>=peak:break
      peak=min(peak,value)
   e+=2
  return min(peak,p**e)
 bound=st.X*prod(strip_block(sig(p,e),pool) for p,e in rows)
 for p in roots:bound*=ev(p,e0[p],a0,b0,0)
 assert bound>B;return (len(roots),len(visited),len(str(bound))-1)
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0)
 for ps,ab in [([3,13,31],[5,11]),([3,13],[5,11,31,127]),([3,13,127],[5,11,31])]:print(ps,ab,solve(ps,ab),flush=True)
