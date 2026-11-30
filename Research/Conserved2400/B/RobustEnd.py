"""External no-five endpoint: adaptive cut on anonymous factors of actual candidate emitter r. No primality assumption on a product used as split modulus."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from AbEndpoint import *
from EndpointSeal import W as PREF

def stripped(n,M):
 while (g:=gcd(n,M))>1:n//=g
 return n
@cache
def firstq(absent):
 fb=3*bad*prod(absent)
 for m in range(1,200000,2):
  if gcd(m,fb)>1:continue
  q=2*m*X-1
  if any(q%p==0 for p in sieve(200)):continue
  if pow(2,q-1,q)==1:return m
 return 200001

class Model:
 def __init__(self,cell,lam,mode,top,require=(),extra=(),fixed=None):
  self.fixed=fixed or {}
  self.lam=lam;c=cells[cell];roots=[*c['present'],*require];forbid=3*bad*prod([*c['absent_extra'],*extra]);self.forbid=forbid;self.cell=cell
  path=f'next970/nforests/{cell}-1.json'
  if path not in Z.NameToInfo:path=f'next970/nforests/{cell}-0.json'
  if path in Z.NameToInfo:ow=dict(json.loads(Z.read(path))['ow'])
  else:ow={t:int(p) for p,ls in ((c['forest'] or {}).get('edges') or {}).items() for t in ls}
  if mode in ('merge','new','bank'):
   for name in sorted(n for n in Z.namelist() if n.startswith('next970/nforests/') and n.endswith('.json')):
    for t,p in json.loads(Z.read(name))['ow']:ow.setdefault(t,p)
  if mode in ('new','bank'):
   for t,p in json.loads((HERE/('Extra11.json' if cell==11 else 'Extra4.json')).read_bytes()):ow.setdefault(t,p)
  if mode=='bank':
   for t,ps in json.loads((HERE/'Bank.json').read_bytes()):ow.setdefault(t,ps[0])
  self.opt={p for p in sp if 3<p<=top and forbid%p and p not in roots};self.roots=roots+sorted(self.opt);todo=list(self.roots);live=set(todo);assert len(live)==len(todo) and all(prime(p) and A%p and p<Q and nosource(p) for p in todo)
  kids=defaultdict(list);self.edges=defaultdict(list)
  for t,p in ow.items():
   if t not in self.roots:kids[p].append(t)
  while todo:
   p=todo.pop()
   for t in kids[p]:
    if not(prime(t) and A%t and t<Q and forbid%t and nosource(t)):continue
    assert t not in live;live.add(t);todo.append(t);self.edges[p].append(t)
  self.pool=A*prod(live);self.small=[p for p in sp if p>3 and forbid%p];self.un=prod(self.small);self.fee=lambda p:lam*(hi(p)-lo(p-1));self.delta=lambda p:max(0,self.fee(p)-hmin(p,forbid)*lo(p)) if p<T else 0
  assert all(nosource(p) for p in self.small) and R**40>A and 1000*(40*1999*(Q-1)+(R-1)*(Q-1)+(R-1)*1999)<(R-1)*1999*(Q-1)
  assert self.small[0]>=17 and all(nosource(p) for p in sieve(2000) if p>3 and forbid%p)
  self.keep=2*lo(T)-self.fee(T);self.den=2*lo(T);assert self.keep>0 and lam*NAT<=2*lo(T)*(T-1)
  self.cap=1000*hi(10);m0=firstq(tuple(sorted(set(c['absent_extra'])|set(extra))));self.m0=m0;self.fixed_base=lo(2*X*(2*m0*X-1)**2*A*R//3)+lam*(lo(4)-hi(3)-1000)-sum(self.delta(p) for p in self.small);self.poolsize=len(live)
 @cache
 def nodeopts(self,p,k):
  h=max(2,k+k%2);de=self.delta(p)-self.fee(p);ls=[];cap=self.cap
  if p in self.fixed:
   if self.fixed[p]<h:return [],cap
   h=self.fixed[p]
  while (cost:=h*lo(p)+de)<cap:
   n=(p**(h+1)-1)//(p-1)
   if gcd(n,self.forbid)==1:
    u=stripped(n,self.pool)
    if gcd(u,self.un)>1:
     for t in self.small:
      if u%t:continue
      e=0
      while u%t==0:e+=1;u//=t
      cost+=e*max(0,lo(t)-(self.fee(t)+hmin(t,self.forbid)-1)//hmin(t,self.forbid))
    if u>=Q:u=1
    if u>1 and rem_safe(u):cost+=lo(u)*self.keep//self.den;u=1
    ch=[]
    for t in self.edges[p]:
     a=n;e=0
     while a%t==0:e+=1;a//=t
     if e:ch.append((t,e))
    if cost<cap:ls.append((cost,u,ch));
    if not ch:cap=min(cap,cost+lo(u)*self.keep//self.den)
   if p in self.fixed:break
   h+=2
  return ls,cap
 def solve(self,free=1,scope=None,optim=False,limit_r=None):
  # r∤free and (scope is None or r|scope). Charge exact rational share of u with r-free part certified by gcd.
  choices={}; losses={}
  @cache
  def parts(u):
   if u<=1:return 0,1
   if optim:return lo(u)*self.keep//self.den,1
   if scope is not None:
    a=stripped(u,scope);left=u//a
   else:a=1;left=u
   if left>1 and free>1:
    v=stripped(left,free);a*=left//v;left=v
   return lo(a)*self.keep//self.den,left
  @cache
  def visit(p,k):
   ls,best=self.nodeopts(p,k);win=None
   for c,u,ch in ls:
    if c>=best:continue
    term,left=parts(u);z=c+term
    for t,e in ch:
     if z>=best:break
     z+=visit(t,e)
    if z<best:best=z;win=(ch,left)
   choices[p,k]=win;return best
  total=self.fixed_base;stack=[]
  for p in self.roots:
   v=visit(p,1)
   if p in self.opt and self.delta(p)<v:total+=self.delta(p)
   else:total+=v;stack.append((p,1))
  while stack:
   item=stack.pop();choice=choices.get(item)
   if choice:
    ch,l=choice;stack.extend(ch)
    if l>1:losses[l]=losses.get(l,0)+lo(l)*self.keep//self.den
  if limit_r is not None:
   # r^h>2q w/3. If (r,scope) provides an independent w lower bound, take it once only.
   total+=lo(limit_r)
  return total//hi(10), sorted(losses,key=losses.get,reverse=True)

def search(cell):
 lam,mode,top,_=PREF[cell];c=Model(cell,lam,mode,top);print('prepared',cell,c.poolsize,flush=True);print('ceiling',c.solve(optim=True)[0],flush=True)
 free=1;groups=[]
 for i in range(100):
  floor,loss=c.solve(free);print('default',i,floor,len(loss),flush=True)
  if floor>2400:break
  if not loss:raise ValueError('no active loss')
  group=loss[:12];groups+=group;free*=prod(group)
 else:raise ValueError('iteration cap')
 print('groups',len(groups),flush=True)
 # To reproduce, disjunction r|one selected cofactor or r∤whole product. No need pairwise coprimality.
 packet=HERE/f'Outer{cell}.json';packet.write_text(json.dumps(groups));
 for j,u in enumerate(groups):
  floor,loss=c.solve(scope=u);print('contaminated',j,floor,len(loss),flush=True)
if __name__=='__main__':search(int(sys.argv[1]))
