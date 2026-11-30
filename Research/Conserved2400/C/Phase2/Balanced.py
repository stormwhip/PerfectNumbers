"""Separate one true q-emitter: use actual p,t row supply to refund just its own price, retaining disjoint sibling premiums."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from EulerResidue import minq,ext

def mark(n,pres,absent,head=16):
 rows,T=state_rows()[n];st=C.State(rows,present=pres,absent=absent);assert not st.conflict;vs,edges,pc=inputs('plus');rs0=[z for z in vs if z not in st.rows and z not in st.bad and st.D%z==0];rs=sorted(set(rs0)|set(pres));ban=set(st.rows)|set(st.bad);kids0=defaultdict(list);kids=defaultdict(list)
 for a,b in edges:
  if a not in ban and b not in ban:kids0[b].append(a)
 seen=set(rs);q=rs[:];ed=[]
 for b in q:
  for a in kids0[b]:
   if a not in seen:seen.add(a);q.append(a);ed.append((a,b));kids[b].append(a)
 C.validate_forest(st,rs,ed,head,pc);assert all(z%4!=1 or (z+1)%T for z in seen);X=st.X;pool=prod(seen)*prod(st.rows);c=486-V(st.S,p);d=st.rows[t]-V(st.S,t);M=p**c*t**d;bad=tuple(st.bad)+(s,);h0={z:max(1,V(st.D,z)) for z in rs};amin={z:h+h%2 for z,h in h0.items()};AA=st.S*prod(sig(z,f) for z,f in amin.items());BB=X*prod(z**f for z,f in amin.items());assert AA<=2*BB
 @cache
 def parts(z,f):
  y=sig(z,f);a,b,ok=vm(z,f)
  if not ok or not cheap(z,f,bad) or a>c or b>d:return None
  ch=[(j,V(y,j)) for j in kids[z] if y%j==0];A,D=AA,BB
  if z in amin:A*=z**amin[z];D*=sig(z,amin[z])
  A*=y;D*=z**f
  for j,h in ch:
   g=h+h%2;A*=sig(j,g);D*=j**g
  if A>2*D:return None
  return y,p**a*t**b,ch
 @cache
 def plain(z,h):
  f=h+h%2;mx=p**maxpart(z,p,c)*t**maxpart(z,t,d);bst=B+1
  for _ in range(head):
   if max(1,z**f//mx**2)>=bst:break
   v=parts(z,f)
   if v:
    y,sup,ch=v;bst=min(bst,max(1,z**f//sup**2)*prod(plain(a,g) for a,g in ch))
   f+=2
  return min(bst,max(1,z**f//mx**2))
 P=prod(plain(z,h0[z]) for z in rs);U=E.basic();K=(X*P)**10*M**19;L=B**10*U;cuts=[]
 for b in range(d+1):
  lo=0;hi=c+1;tv=t**b
  while lo<hi:
   a=(lo+hi)//2;m=p**a*tv
   if K*(2*T*m-1)**10>L*m**19:lo=a+1
   else:hi=a
  if lo<=c:cuts.append((p**lo*tv,lo,b))
 if not cuts:return 'price',None,None
 # R is an upper bound for the row supply; the refund M^9 has exact integer divisibility. Marking may occur only when q divides the actual row. Use uniform min Q; if its entire sigma is smaller, no mark at that row.
 q0=min(minq(T*m,tuple(st.bad)) for m,a,b in cuts)
 @cache
 def marked(z,h):
  f=h+h%2;mx=p**maxpart(z,p,c)*t**maxpart(z,t,d);ub=M**9;bst=(B+1)**10*ub
  for _ in range(head):
   v=parts(z,f)
   if v:
    y,sup,ch=v;prem=max(1,z**f//sup**2);child=[(plain(a,g),marked(a,g)) for a,g in ch];P0=prod(x for x,w in child);pure=prem*P0
    if y>=q0*sup:bst=min(bst,P0**10*(M//sup)**9)
    for x,w in child:bst=min(bst,(pure//x)**10*w)
   f+=2
  # Descendant emitter has whole y<=M, hence scaled value >=1. All ordinary siblings still nonnegative. If z emits q itself its entire supply <=mx.
  return min(bst,(M//mx)**9,max(1,z**f//mx**2)**10)
 W=min([(P//plain(z,h0[z]))**10*marked(z,h0[z]) for z in rs],default=None);worst=None;co=None
 for m,a,b in cuts:
  mat=T*m;Q=minq(mat,tuple(st.bad));fixedout=all(ext(z,f,pool,mat,tuple(st.bad))==strip_fixed(z,f,pool) for z,f in rows)
  if not fixedout:score=0
  else:
   # For a larger m within this suffix, Q=2Tm-1 in the two rational price bounds. minq(mat) is not necessarily monotone sufficiently fast RELATIVE TO m; do NOT use it for this price bound.
   Q=2*mat-1;R0=(2*X*Q**2)**10;C0=3**10*U;anon=R0*P**10*(M//m)**10//C0;named=anon if W is None else R0*W*M**10//(C0*m**19);score=min(anon,named)
  if worst is None or score<worst:worst=score;co=[a,b]
 return ('cut' if worst>B**10 else 'open'), (len(str(worst))-1)//10 if worst else 0,co
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);book=json.loads((HERE/'SupportPilot.json').read_bytes());out={}
 for n,ss in book.items():
  out[n]={}
  for a,row in ss.items():
   if row[0]!='open':continue
   pres=[z for j,z in enumerate(SM) if int(a)>>j&1];absent=[z for z in SM if z not in pres];res=mark(n,pres,absent);out[n][a]=res;print(n,a,res,flush=True)
 (HERE/'MarkPilot.json').write_text(json.dumps(out))
