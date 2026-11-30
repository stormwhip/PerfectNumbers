"""Optimize many rational incoming-column shares by the actual minimizing forest; only integer final weights and exact, independently replayable tree lower bounds matter. All true rows may emit along any edge; ownership restricts activation only."""
from pathlib import Path
import sys,json
from math import prod,gcd,log
sys.path.insert(0,str(Path(__file__).resolve().parent));from Indiv import *

class Model:
 def __init__(self,n,mode,mask=None,extra=(),head=32):
  rr,T=state_rows()[n];pres=[] if mask is None else [z for j,z in enumerate(SM) if mask>>j&1];ab=[] if mask is None else [z for z in SM if z not in pres];st=C.State(rr+list(extra),present=pres,absent=ab);self.valid=not st.conflict;self.st=st;self.head=head
  vs,es,ck=graphmode(mode);roots,_=graph(st,vs,es,T);roots=sorted((set(roots)|set(pres))-set(st.rows));ban=set(st.rows)|set(st.bad);adj=defaultdict(list);self.kids=kids=defaultdict(list)
  for a,b in es:
   if a not in ban and b not in ban:adj[b].append(a)
  seen=set(roots);q=roots[:];ed=[]
  for z in q:
   for a in adj[z]:
    if a not in seen:seen.add(a);q.append(a);ed.append((a,z));kids[z].append(a)
  C.validate_forest(st,roots,ed,head,ck);assert all(z%4!=1 or (z+1)%T for z in seen);self.roots=roots;self.labels=seen;self.named=prod(seen);self.pool=self.named*prod(st.rows);self.h0={z:max(1,V(st.D,z)) for z in roots};self.cp=486-V(st.S,p);self.ct=st.rows[t]-V(st.S,t);self.A=st.S*prod(sig(z,h+h%2) for z,h in self.h0.items());self.D=st.X*prod(z**(h+h%2) for z,h in self.h0.items());self.valid=self.valid and self.A<=2*self.D
  @cache
  def row(z,f):
   y=sig(z,f);u,v,ok=vm(z,f)
   if not ok or u>self.cp or v>self.ct or any(y%b==0 for b in st.bad):return None
   ch=[(j,V(y,j)) for j in kids[z] if y%j==0];a=self.A*y;b=self.D*z**f
   if z in self.h0:g=self.h0[z]+self.h0[z]%2;a*=z**g;b*=sig(z,g)
   for j,h in ch:g=h+h%2;a*=sig(j,g);b*=j**g
   if a>2*b:return None
   return y,ch,strip_block(y,self.pool)
  self.row=row
 def solve(self,W,k=8,trace=False):
  st=self.st;bud=B**k+1;assert all(z in self.labels and 0<w<k for z,w in W.items());groups={v:prod(z for z in W if W[z]==v) for v in set(W.values())}
  if not self.valid:return bud,{}
  def income(y):return prod((y//strip_block(y,K))**v for v,K in groups.items())
  @cache
  def node(z,h):
   f0=h+h%2;f=f0;best=bud;path=None;pw=k-W.get(z,0)
   for _ in range(self.head):
    basal=z**(f*pw)
    if basal>=best:break
    r=self.row(z,f)
    if r:
     y,ch,out=r;cost=basal*out**k*income(y)
     if cost<best:
      for a,g in ch:
       cost*=node(a,g)[0]
       if cost>=best:break
      if cost<best:best=cost;path=(f,y,ch)
    f+=2
   if z**(f*pw)<best:best=z**(f*pw);path=(f,1,[])
   return best,path
  X0=st.X*prod(strip_block(sig(z,f),self.pool) for z,f in st.rows.items());score=X0**k*income(st.S)*prod(node(z,h)[0] for z,h in self.h0.items());
  if not trace or score>B**k:return score,{}
  # At current minimizer, integer gradient in each column = known inflow minus counted exponent. For truncated node tail use zero outflow and bare exponent.
  spend={};incoming=st.S
  def walk(z,h):
   nonlocal incoming
   f,y,ch=node(z,h)[1];spend[z]=f;incoming*=y
   for a,g in ch:walk(a,g)
  for z,h in self.h0.items():walk(z,h)
  D={z:V(incoming,z)-spend.get(z,0) for z in self.labels if incoming%z==0 or z in spend}
  return score,D
 def optimize(self,k=8,rounds=80):
  W={};best=0;bestw={};val,W0=self.solve({},k,True)
  for i in range(rounds):
   val,D=self.solve(W,k,True)
   if val>best:best=val;bestw=W.copy()
   if val>B**k:break
   # Coordinates of highest total deficiency update; different step sizes permit escaping flat tied minimizers. All adaptation is discovery.
   eta=2 if i<15 else 1;ls=sorted(D,key=lambda z:-abs(D[z])*log(z));move=False
   for z in ls[:(28 if i%7 else 100)]:
    old=W.get(z,0);new=max(0,min(k-1,old+(eta if D[z]>0 else -eta if D[z]<0 else 0)))
    if old!=new:move=True
    if new:W[z]=new
    else:W.pop(z,None)
   if not move:break
  return best,bestw
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=sys.argv[1];ns=sys.argv[2:];out={}
 for n in ns:
  m=Model(n,mode);v,w=m.optimize();r=[(len(str(v))-1)//8,w,v>B**8];out[n]=r;print(n,r[0],len(w),r[2],flush=True);(HERE/f'Opt_{mode}_{ns[0].replace(",","x")}.json').write_text(json.dumps(out))
