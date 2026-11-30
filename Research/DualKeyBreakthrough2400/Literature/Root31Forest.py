"""Frozen-tree relaxation for (31,2): variable exact third row at 3 and per-prime parity. No ownership graft trusted as arithmetic."""
from pathlib import Path
import sys,json,gzip,time
from math import prod,gcd,isqrt
from functools import cache
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
HERE=Path(__file__).resolve().parent;R=HERE.parents[1];O=R/'AstraFinalAfternoon2400'/'Overnight31Two';W=O/'Work';B=10**2400
sys.path.insert(0,str(HERE));from Root31Bank import fetch,maps
sys.path.insert(0,str(R/'UnifiedEvening2400'/'F'));import ForestAudit as V
@cache
def sig(p,h):return (p**(h+1)-1)//(p-1)
def val(y,p):
 n=0
 while y%p==0:n+=1;y//=p
 return n
def strip(y,r):
 while (d:=gcd(y,r))!=1:y//=d
 return y
class Index:
 def __init__(self,vals):
  self.arr=sorted(vals);self.layers=[self.arr]
  while len((a:=self.layers[-1]))>1:self.layers.append([a[i]*(a[i+1] if i+1<len(a) else 1) for i in range(0,len(a),2)])
 @cache
 def factors(self,y):
  v=gcd(y,self.layers[-1][0]);out=[]
  def go(v,i,j):
   if v==1:return
   if i==0:out.append(v);return
   l=gcd(v,self.layers[i-1][2*j]);go(l,i-1,2*j);go(v//l,i-1,2*j+1)
  go(v,len(self.layers)-1,0);return tuple(out)
 @cache
 def outside(self,y):
  return strip(y,prod(self.factors(y)))
@cache
def af(p,h):return F(sig(p,h),p**h)
def setup(h,doauth):
 tr=fetch(W/f'Best{172 if h==192 else h}.json');D0=3*sig(331,h); rr=set(tr['roots']);edges=dict(tr['owners']);allowed=set(edges)|rr
 if (HERE/'Root31Bank.json').exists():
  db=fetch(HERE/'Root31Bank.json'); allowed={q for q in allowed if q<2**64 or str(q) in db}
  if doauth:
   by=defaultdict(list)
   for q in allowed:
    if q>=2**64:by[db[str(q)]].append(str(q))
   for fp,qs in by.items():
    ms=maps(fetch(R/fp))
    for q in qs:V.primes[q]=next(dd[q] for dd in ms if q in dd and isinstance(dd[q],list) and dd[q] and isinstance(dd[q][0],list) and len(dd[q][0])==5 and str(dd[q][0][0])==q)
   assert all(V.prime(q) for q in allowed)
 elif doauth:raise ValueError('no certificate bank')
 # All known authenticated labels can still serve as compulsory NEW roots even if former parents dropped.
 allowed.update((5,13,17,23,29,37,41,43));allowed.difference_update([3,7,11,19,31,331]);return allowed,edges
class Replay:
 def __init__(self,h,head,auth):
  self.h=h;self.head=head;self.nodes,ed=setup(h,auth);self.ix=Index(self.nodes|{3,31,331});self.D0=3*sig(331,h);self.X0=31**2*331**h
  self.edges={c:p for c,p in ed.items() if c in self.nodes and p in self.nodes};self.kids=defaultdict(list);self.forced=set(self.ix.factors(self.D0))&self.nodes
  # Roots from 3-row (and extra case primes) cannot be simultaneously counted as children. Cut incoming edges globally for all feasible 3 exponents.
  self.rows={};self.possible=set(self.forced)|({5,13,17,23,29,37,41,43}&self.nodes)
  self.tail=2;self.bad=7*11*19
  for k in range(2,5100,2):
   X=self.X0*3**k
   if X*strip(self.D0,3)>B:self.tail=k;break
   y=sig(3,k)
   if gcd(y,self.bad)>1 or val(y,31)>2 or val(y,331)>h-1:continue
   f=self.D0*y; plain=strip(f,3*31*331);lb=X*plain
   if lb>B:continue
   rt={p:val(plain,p) for p in self.ix.factors(plain) if p in self.nodes};self.possible.update(rt);self.rows[k]=(X,plain,rt,X*self.ix.outside(plain))
  else:raise ValueError('incomplete 3 tail')
  for c,p in self.edges.items():
   if c not in self.possible:self.kids[p].append(c)
  self.I=af(31,2)*af(331,h)
 @cache
 def row(self,p,e):
  y=sig(p,e)//(2 if e%2 else 1);owned=[(c,val(y,c)) for c in self.kids[p] if y%c==0];return y,self.ix.outside(y),owned
 @cache
 def node(self,p,c,mode,bad):
  if mode==1:return min(self.node(p,c,3,bad),self.node(p,c,2,bad)) if p%4==1 and gcd(p+1,bad)==1 else self.node(p,c,3,bad)
  sp=mode==2;e=c+((1-c)%4 if sp else c%2);best=B+1;step=4 if sp else 2;ct=0
  while ct<self.head and p**e<best:
   # test invalid row by modular exponent before large integers; 31 column ceiling 2, unknown 3 unpriced.
   if any((e+1)%r==0 if p%r==1 else pow(p,e+1,r)==1 for r in small_ban(bad)) or sig(p,e)%31**3==0:e+=step;continue
   ct+=1;y,out,kids=self.row(p,e);v=p**e*out;cost=[self.node(c,k,0,bad) for c,k in kids];v*=prod(cost)
   best=min(best,v)
   if mode==3:
    for (c,k),w in zip(kids,cost):best=min(best,v//w*self.node(c,k,1,bad))
   e+=step
  return min(best,p**e)
 def score(self,k,add=(),exclude=()):
  X,D,rt,base=self.rows[k];rt=rt|{p:1 for p in add if p not in rt};excluded=set(exclude)
  if excluded&rt.keys():return B+1
  # minimal abundancy using even components, adjust once if Euler at one root; additional ordinary discounts if exponent 1 forced.
  I=self.I*af(3,k)*prod(af(p,c+c%2) for p,c in rt.items());lo=min([I]+[I/af(p,c+c%2)*af(p,c+(1-c)%4) for p,c in rt.items() if p%4==1]);
  if lo>=2:return B+1
  banned=7*11*19*prod(excluded|{r for r in (5,13,17,23,29) if r not in rt and lo*af(r,1)>2});bad=prod(set(small_ban(banned)))
  costs={p:self.node(p,c,0,bad) for p,c in rt.items()};v=base*prod(costs.values());return min([v]+[v//costs[p]*self.node(p,c,1,bad) for p,c in rt.items() if p%4==1])
@cache
def small_ban(n):return [p for p in (5,7,11,13,17,19,23,29,37,41,43) if n%p==0]
def run(h,hd,auth):
 t=time.time();rr=Replay(h,hd,auth);print('start',h,'rows',len(rr.rows),'prep',time.time()-t,flush=True);res={};
 for k in rr.rows:
  v=rr.score(k)
  if v<=B:
   # 5-status is exhaustive; a forced optional cannot appear below another tree node because its incoming edge was cut globally.
   for sp in [(5,), (5,13)]:
    vals=[rr.score(k,[p for p,z in zip(sp,b) if z],[p for p,z in zip(sp,b) if not z]) for b in product((0,1),repeat=len(sp))];v=max(v,min(vals))
    if v>B:break
  if v<=B:res[k]=len(str(v))-1
 print('remaining',h,len(res),'min',min(res.values(),default=2400),'lowest',sorted(res.items(),key=lambda x:x[1])[:9],time.time()-t,flush=True);return res
if __name__=='__main__':
 assert __debug__;h=int(sys.argv[1]);hd=int(sys.argv[2]);r=run(h,hd,'--discover' not in sys.argv);f=HERE/f'Root31Forest{h}.json';z={'h':h,'head':hd,'remain':r}
 if '--save' in sys.argv and '--discover' not in sys.argv:f.write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
 if '--verify' in sys.argv:assert json.loads(json.dumps(z))==fetch(f)
