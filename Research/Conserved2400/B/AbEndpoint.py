"""Endpoint non-five forest + abundance dual, directed integer micro-nats."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Endpoint import *
from decimal import Decimal,localcontext,ROUND_FLOOR
@cache
def rem_safe(z):
 # A composite need not be prime-certified if every possible divisor-emitter is impossible. At the endpoint r|z => r|z and r | (2m-3)w-3. For now only take whole verified primes proved not to be emitters.
 if z<2**63 and z%2 and z>2 and prime64(z) and nosource(z):return True
 return False
NAT=10**6
@cache
def lo(n):
 if n==1:return 0
 with localcontext() as ctx:
  ctx.prec=50;return int((Decimal(n).ln().next_minus()*NAT).to_integral_value(rounding=ROUND_FLOOR))
def hi(n):return lo(n)+2
@cache
def hmin(t,fb):
 h=2
 while gcd((t**(h+1)-1)//(t-1),fb)!=1:h+=2
 return h
T=3000;sp=sieve(T);R_EXT=2000

def dual(cell,lam,which='all',required=(),extra=(),fixed=None,direct=True,top=0,leak=False,s=856,mu=0):
 fixed=fixed or {};assert 776<=s<=856 and (not mu or direct)
 y=3**s;q=2*y-1;capu=856-s
 c=cells[cell];roots=[*c['present'],*required];forbid=prod([*c['absent_extra'],*extra])*bad*(3 if not capu else 1)
 # Zero ordinary supply of 3 is built into forbid.
 path=f'next970/nforests/{cell}-1.json'
 if path not in Z.NameToInfo:path=f'next970/nforests/{cell}-0.json'
 if path in Z.NameToInfo:ow=dict(json.loads(Z.read(path))['ow'])
 else:ow={t:int(p) for p,ls in ((c['forest'] or {}).get('edges') or {}).items() for t in ls}
 if which in ('merge','side','new'):
  for nm in sorted(n for n in Z.namelist() if n.startswith('next970/nforests/') and n.endswith('.json')):
   for t,p in json.loads(Z.read(nm))['ow']:ow.setdefault(t,p)
 if which=='new':
  for t,p in json.loads((HERE/('Extra11.json' if cell==11 else 'Extra4.json')).read_bytes()):ow.setdefault(t,p)
 # Optional roots p<=top pay a price only conditional on their true inclusion.
 # Their extinction or presence is priced separately below through the abundance dual.
 opt=[p for p in sp if 3<p<=top and forbid%p and p not in roots and (which!='side' or p not in ow)];roots+=opt
 kids=defaultdict(list)
 for t,p in ow.items():
  if t not in roots:kids[p].append(t)
 edges=defaultdict(list);live=set(roots);todo=list(live);assert len(live)==len(roots) and all(p<q and A%p and prime(p) and forbid%p for p in roots)
 while todo:
  p=todo.pop()
  for t in kids[p]:
   if t>=q or not A%t or not prime(t) or forbid%t==0 or (not direct and not nosource(t)):continue
   assert t not in live;live.add(t);edges[p].append(t);todo.append(t)
 P=prod(live);small=[t for t in sp if t>3 and forbid%t];pool=3*P*A;un=prod(small);L=hi(T);cap=1000*hi(10)
 # Isolate enormous static prime pool once per source-length using a product-tree-free first reduction.
 @cache
 def outside(n):
  z=n
  while (g:=gcd(z,pool))>1:z//=g
  return z
 assert lam*NAT<=2*lo(T)*(T-1)
 def fee(p):return lam*(hi(p)-lo(p-1))
 def delta(p):return max(0,fee(p)-hmin(p,forbid)*lo(p)) if p<T else 0
 disc=sum(delta(p) for p in small)
 # For large p use fraction lo(T)-lam*H_T/2 of lo(T). Directed conservative rounding.
 keep=2*lo(T)-fee(T);den=2*lo(T)
 @cache
 def node(p,k):
  h=max(2,k+(k%2));best=cap;de=delta(p)-fee(p)
  if p in fixed:
   if fixed[p]<h:return cap
   h=fixed[p]
  x=p**h
  while h*lo(p)+de<best:
   n=(x*p-1)//(p-1)
   if gcd(n,forbid)==1:
    z=outside(n)
    b=0;u=n
    while u%3==0:b+=1;u//=3
    val=h*lo(p)+de+mu*b
    if z>1:
     u=z
     if gcd(un,u)>1:
      for t in small:
       if u%t:continue
       w=max(0,lo(t)-((fee(t)+hmin(t,forbid)-1)//hmin(t,forbid)));v=0
       while u%t==0:u//=t;v+=1
       if direct or nosource(t):val+=w*v
     if u<q and (direct or u<R_EXT or rem_safe(u)):val+=lo(u)*keep//den
     elif leak and not direct and u<Q:
      # A retained residual may hit r: globally refund at most one entire r^h.
      val+=lo(u)*keep//den
    for t in edges[p]:
     if val>=best:break
     u=n;e=0
     while u%t==0:e+=1;u//=t
     if e:val+=node(t,e)
    best=min(best,val)
   if p in fixed:break
   h+=2;x*=p*p
  return best
 # All normal components OUTSIDE A and 3,q must supply at least ln(4/3)-1/1000.
 assert R**40>A and 40*100000<R-1 and 100000<Q
 need=lo(4)-hi(3)-1000
 if not direct:
  assert all(nosource(p) for p in roots);sam=sieve(2000)
  assert all(nosource(p) for p in sam if p>3 and forbid%p)
  assert 1000*(40*1999*(Q-1)+(R-1)*(Q-1)+(R-1)*1999)<(R-1)*1999*(Q-1)
 base=X*q*max(A*R,2*q//3,q*y*A//(max(W,q)*(W//y+4))) if direct else (X*q*A*R if leak else 2*X*q*q*A*R//3)
 assert direct or s==856
 cost=sum((min(delta(p),node(p,1)) if p in opt else node(p,1)) for p in roots)+lam*need-disc-mu*capu
 return (lo(base)+cost)//hi(10),len(live)

if __name__=='__main__':
 vals=list(map(int,sys.argv[1:]));lam=vals[0] if vals else 1000
 for i in (vals[1:] or range(12)):print(i,lam,dual(i,lam),flush=True)
