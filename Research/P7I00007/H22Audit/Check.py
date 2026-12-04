"""Independent h=22 verifier. Only the prior window proof and prime primitive are shared."""
from collections import Counter,defaultdict
from functools import cache
from math import gcd,prod
from pathlib import Path
import gzip,json,runpy,sys,argparse
H=Path(__file__).resolve().parent;R=H.parents[1];project=H.parent;up=project/'H22Next';sys.path.insert(0,str(R/'NightSevenForest/Release'));import PrimeCheck as PC
P=4534166740403;Z=134310838217021549640231207000497;B=10**2400;M=P**11;Q=2*M-1
rootrows=((7,18),(P,22));support={'3':({3},{5,19}),'5':({5},{3,19}),'none':(set(),{3,5,19})}

def unique(items):
 d=dict(items);assert len(d)==len(items);return d

def load(p):
 raw=p.read_bytes();return json.loads(gzip.decompress(raw) if p.suffix=='.gz' else raw,object_pairs_hook=unique)

@cache
def sigma(p,e):return (p**(e+1)-1)//(p-1)

def val(n,p):
 e=0
 while n%p==0:n//=p;e+=1
 return e

def outside(n,pool):
 while (g:=gcd(n,pool))!=1:n//=g
 return n

@cache
def q_free(n):
 # q >= Q, q == -1 (mod M), q == 1 (mod 4). If a multiple, n/q
 # is a positive integer in the progression with residue -n modulo M.
 k=M-1-((n-1)%M);k=k or M
 maxk=n//Q
 if k>maxk:return True
 if k+M<=maxk:return False
 return n%k!=0 or (n//k)%4!=1

def ordinary(p):return p<Q or (p+1)%M!=0

class Check:
 def __init__(self,ec,pock):
  self.ec=ec;self.pock=pock;self.opens=[];self.stats=Counter()
  @cache
  def prime(q):
   assert type(q) is int and q>=2
   if q<2**64:return PC.prime64(q)
   if str(q) in ec:
    n=q
    for row in ec[str(q)]:assert row[0]==n;n=PC.level(*row)
    return PC.prime64(n)
   fs=pock[str(q)];f=1;seen=set()
   for p,e,a in fs:
    assert 2<=p<q and p not in seen and type(e) is int and e>0 and prime(p);seen.add(p);f*=p**e
    assert (q-1)%p==0 and pow(a,q-1,q)==1 and gcd(q,pow(a,(q-1)//p,q)-1)==1
   return f*f>q and (q-1)%f==0
  self.prime=prime
 def scope(self,b):return support[b]
 def walk(self,b,tail,t,arcs=None):
  typ=t[0];self.stats[typ]+=1;present,ban=self.scope(b);rows=rootrows+tail;fixed=dict(rows)
  assert len(fixed)==len(rows) and all(self.prime(p) and ordinary(p) and type(e) is int and e>=2 and not e%2 and p not in ban for p,e in rows)
  X=prod(p**e for p,e in rows);S=prod(sigma(p,e) for p,e in rows);D=S//gcd(S,X);con=(gcd(S,prod(ban))!=1 or any(D%p==0 for p in fixed) or S>2*X or X*D>B)
  if typ=='conflict':assert len(t)==1 and con,(b,tail);return
  assert not con
  if typ=='open' and len(t)==1:self.opens.append((b,tail));return
  if typ=='open':assert len(t)==4;bits,roots,refs=t[1:]
  else:
   assert typ in ('forest','split') and len(t)==(3 if typ=='forest' else 5);roots,refs=t[1:3]
  if arcs is None:edges=refs
  else:
   assert all(type(i) is int and 0<=i<len(arcs) for i in refs);edges=[arcs[i] for i in refs]
  rs=set(roots);owner=dict(edges);vs=rs|set(owner);assert len(roots)==len(rs) and len(edges)==len(owner) and not rs&set(owner)
  assert all(self.prime(p) and p not in ban and p not in fixed and p>2 and ordinary(p) for p in vs)
  assert all(D%p==0 or p in present for p in rs);assert all(z in vs and D%p and p not in present for p,z in edges)
  kids=defaultdict(list)
  for p,z in edges:kids[z].append(p)
  seen=set();stack=list(rs)
  while stack:
   p=stack.pop();assert p not in seen;seen.add(p);stack.extend(kids[p])
  assert seen==vs
  # Equality of the Euler prime with a fixed row or any vertex has been
  # excluded separately. The prior h22 theorem gives q exterior to sigma(X0).
  reserve=all(q_free(sigma(p,e)) for p,e in tail)
  Dother=D
  for p in roots:
   while Dother%p==0:Dother//=p
  base=X*Dother*(Q if reserve else 1);pool=prod(vs)*D*prod(fixed)
  # Each active row is a different ordinary prime power. Exponents are
  # exhaustive, and all outgoing cofactors are stripped of the full support.
  limits=[(p**(e+1))//gcd(S,p**(e+1)) for p,e in rows]
  @cache
  def at(p,e):
   s=sigma(p,e)
   if gcd(s,prod(ban))!=1 or any(s%n==0 for n in limits):return B+1
   ext=outside(s,pool)
   if reserve and not q_free(ext):ext=1
   v=p**e*ext
   for c in kids[p]:
    if s%c==0:v*=least(c,val(s,c))
   return v
  @cache
  def least(p,low):
   best=B+1;e=max(2,2*((low+1)//2));w=p**e
   while w<best:
    best=min(best,at(p,e));e+=2;w*=p*p
   return best
  lo={p:max(1,val(D,p)) for p in roots};vals={p:least(p,lo[p]) for p in roots};floor=base*prod(vals.values())
  if typ=='forest':assert floor>B,(b,tail,floor.bit_length());return
  if typ=='open':assert floor<=B and floor.bit_length()==bits;self.opens.append((b,tail));return
  assert floor<=B;q,children=t[3:];assert q in rs;rest=base*prod(v for p,v in vals.items() if p!=q);budget=B//rest;accepted=[]
  e=max(2,2*((lo[q]+1)//2));bare=q**e
  while bare<=budget:
   if at(q,e)<=budget:accepted.append(e)
   bare*=q*q;e+=2
  assert accepted==[k for k,c in children],(b,tail,q,accepted,[k for k,c in children]);at.cache_clear();least.cache_clear()
  for e,c in children:self.walk(b,tail+((q,e),),c,arcs)

def prerequisites(check,upstream):
 assert __debug__
 if upstream:runpy.run_path(str(project/'H22/Replay.py'),run_name='__main__')
 assert sigma(7,18)==419*P and all(check.prime(n) for n in (3,5,7,19,P,Z))
 assert sigma(7,18)*13*6>2*7**18*9*5
 x=7**18*P**22;D=419*sigma(P,22);assert gcd(x,D)==1 and val(D,Z)==1 and Z<Q
 assert x*(D//Z)*Z**60>B  # >=60 is excluded; the table may overcover smaller exponents.

def main():
 pa=argparse.ArgumentParser();pa.add_argument('packet',type=Path,nargs='?',default=up/'Packet.json.gz');pa.add_argument('--upstream',action='store_true');pa.add_argument('--require-closed',action='store_true');a=pa.parse_args();d=load(a.packet)
 c=Check(d['ecpp'],d.get('pock',{}));prerequisites(c,a.upstream);arcs=d['arcs'];domain=d['trees'];assert set(domain)==set(support)
 for b,group in domain.items():
  assert set(group)=={str(e) for e in range(2,60,2)}
  for e in range(2,60,2):c.walk(b,((Z,e),),group[str(e)],arcs)
 print(json.dumps({'h':22,'scopes':87,'nodes':c.stats,'proved':not c.opens,'open_paths':c.opens}));assert not a.require_closed or not c.opens
if __name__=='__main__':main()
