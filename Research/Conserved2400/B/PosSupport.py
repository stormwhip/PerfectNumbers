"""s=856 positive-five exact exponent and small-support case: integer no-three forest with lower-abundance cuts at each root. No pricing of five-demand here; only true 5 exponent rows."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from PlusFive import *
from fractions import Fraction
pos=json.loads(BOOK.read_bytes())['cell11']

@cache
def parents(d,cell):
 o={};cf=pos[cell]['forest'] or {}
 for b,ls in cf.get('edges',{}).items():
  for t in ls:o[t]=int(b)
 # replace 5-derived children with actual known root children; old edges remain useful iff divisible.
 for mode in (1,0):
  nm=f'next970/forests/{d}-{mode}.json'
  if nm in Z.NameToInfo:
   for t,p in json.loads(Z.read(nm))['owners']:o.setdefault(t,p)
 for t in fact5(d):o[t]=5
 for nm in sorted(n for n in Z.namelist() if n.startswith('next970/nforests/') and n.endswith('.json')):
  for t,p in json.loads(Z.read(nm))['ow']:o.setdefault(t,p)
 for t,ps in json.loads((HERE/'Bank.json').read_bytes()):o.setdefault(t,ps[0])
 return o

def run(d,cell):
 c=pos[cell];roots=c['present'];F=3*bad*prod(c['absent_extra']);s5=(5**(d+1)-1)//4;assert 5 in roots
 seed={p for p in fact5(d) if A%p and p<Q};base=(X*Q*max(A*R,2*Q//3,Q*X*A//(max(W,Q)*7)));O=parents(d,cell);assert all(prime(p) for p in roots)
 if gcd(s5,F)>1:return 2600
 req={p:2 for p in (set(roots)|seed)-{5}};req[5]=d
 for p in req:
  while p!=5 and gcd((p**(req[p]+1)-1)//(p-1),F)>1:req[p]+=2
 def abundance(ps):
  return prod((p**(h+1)-1) for p,h in ps.items())*(W-1)>=4*X*prod((p-1)*p**h for p,h in ps.items())
 if abundance(req):return 2600
 kids=defaultdict(list);edges=defaultdict(list);live=set(roots);todo=list(live)
 for t,p in O.items():
  if t not in roots:kids[p].append(t)
 while todo:
  p=todo.pop()
  for t in kids[p]:
   if not(A%t and t<Q and prime(t) and F%t):continue
   assert t not in live;live.add(t);todo.append(t);edges[p].append(t)
 P=prod(live)*A;cap=10**790
 @cache
 def node(p,k):
  h=d if p==5 else max(2,k+k%2);x=p**h;best=cap
  while x<best:
   n=(x*p-1)//(p-1)
   if gcd(n,F)==1:
    # Mandatory immediate children over the actual row can already force I(N)>2.
    upd={**req,p:h};cs=[]
    for t in edges[p]:
     e=0;v=n
     while v%t==0:e+=1;v//=t
     if not e:continue
     he=max(2,e+e%2)
     while gcd((t**(he+1)-1)//(t-1),F)>1:he+=2
     upd[t]=max(he,upd.get(t,0));cs.append((t,e))
    if not abundance(upd):
     u=n
     while (g:=gcd(u,P))>1:u//=g
     v=x*(u if u<Q else 1)
     for t,e in cs:
      if v>=best:break
      v*=node(t,e)
     best=min(best,v)
   if p==5:break
   h+=2;x*=p*p
  return best
 v=prod(node(p,1) for p in roots);return len(str(v*base))-1
if __name__=='__main__':
 d=int(sys.argv[1]);
 for cell in (list(map(int,sys.argv[2:])) or range(30)):print(d,cell,run(d,cell),flush=True)
