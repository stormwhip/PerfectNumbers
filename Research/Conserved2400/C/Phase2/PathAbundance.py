"""Ancestor path abundance strengthened forest: each exact emitting ancestry is mandatory CONDITIONAL to that node. Independent siblings charge minimum powers of all simultaneously activated children EXACTLY ONCE. Does not assume cheapest attained at all subtrees together."""
from pathlib import Path
import sys,json
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from EmitGraph import emitgraph

def ancestry(n,mode,mask=None,extra=(),head=30):
 rows,T=state_rows()[n];rows=rows+list(extra);pres=[] if mask is None else [z for j,z in enumerate(SM) if mask>>j&1];absent=[] if mask is None else [z for z in SM if z not in pres];st=C.State(rows,present=pres,absent=absent)
 if st.conflict:return 'conflict',None
 vs,edges,ck=emitgraph(mode) if type(mode)==int else emitgraph(int(mode[4:]),'brace' if mode.startswith('brac') else 'special' if mode.startswith('spec') else True);rs,ed0=graph(st,vs,edges,T);rs=sorted((set(rs)|set(pres))-set(st.rows));bad=set(st.rows)|set(st.bad);adj=defaultdict(list);kids=defaultdict(list)
 for a,b in edges:
  if a not in bad and b not in bad:adj[b].append(a)
 seen=set(rs);queue=rs[:];ed=[]
 for b in queue:
  for a in adj[b]:
   if a not in seen:seen.add(a);queue.append(a);ed.append((a,b));kids[b].append(a)
 C.validate_forest(st,rs,ed,head,ck);assert all(z%4!=1 or (z+1)%T for z in seen);pool=prod(st.rows)*prod(seen);h0={z:max(1,V(st.D,z)) for z in rs};
 def aff(z,k):return Fraction(sig(z,k),z**k)
 def mn(z,h):return aff(z,h+h%2)
 ini=Fraction(st.S,st.X)*prod(mn(z,h0[z]) for z in rs);c=486-V(st.S,p);d=st.rows[t]-V(st.S,t)
 if ini>2:return 'abund',None
 # Exact rational abundance A_prior includes this row at its minimum. To avoid expensive repeated fractions in deep leaves, after five levels round downward the ratio to a fixed grid while preserving strict inequality direction.
 @cache
 def node(z,h,prior,depth):
  if prior>2:return B+1
  e=h+h%2;rest=prior/mn(z,h);best=B+1;f=e
  for _ in range(head):
   q=z**f
   if q>=best:break
   y=sig(z,f);a,b,ok=vm(z,f)
   if ok and a<=c and b<=d and all(y%j for j in st.bad):
    sub=[(j,V(y,j)) for j in kids[z] if y%j==0];value=rest*Fraction(y,q)*prod(mn(j,g) for j,g in sub)
    if value<=2:
     oo=strip_block(y,pool);cc=q*oo
     if cc<best:
      v=value if depth<1 else Fraction(value.numerator*100000//value.denominator,100000)
      for j,g in sub:
       cc*=node(j,g,v,depth+1)
       if cc>=best:break
      best=min(best,cc)
   f+=2
  return min(best,z**f)
 F=st.X*prod(strip_block(sig(z,f),pool) for z,f in rows)*prod(node(z,h0[z],ini,0) for z in rs);return ('cut' if F>B else 'open'),len(str(F))-1
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=int(sys.argv[1]);names=sys.argv[2:] or [n for n,row in json.loads((HERE/f'LoopGrid{mode}.json').read_bytes()).items() if row[0]=='open'];out={}
 for n in names:
  row={};out[n]=row
  for a in range(16):row[str(a)]=ancestry(n,mode,a)
  print(n,[a for a,v in row.items() if v[0]=='open'],flush=True);(HERE/f'Anc{mode}.json').write_text(json.dumps(out))
