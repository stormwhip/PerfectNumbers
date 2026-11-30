"""Uniform disjoint donor forest for 41 rows and all surviving third-coordinate states."""
from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path(__file__).parent));from Verify import *
from fractions import Fraction
from collections import defaultdict
@cache
def aff(p,e):return Fraction(S(p,e),p**e)
def load():
 d=json.loads((H/'Rows.json').read_bytes());rec={}
 for tag,v in d.items():
  f,k=map(int,tag.split(','));z=int(v['pivot']);pk=((7,34),(T,f),(A.Q[f],k));rec[tag]=pk
  for j in v['remain']:rec[tag+','+str(j)]=pk+((z,j),)
 return rec
class Donor:
 def __init__(self,rec,head=28):
  self.head=head;self.state={};tree=next(x['tree'] for x in A.old['records'] if x['f']==52);tr=set(tree['roots'])|{p for p,q in tree['owners']};fixed={p for pk in rec.values() for p,e in pk};U=set(fixed);self.rs=set();self.kids=defaultdict(list);valid=A.cache(A.Recheck(A.old['ecpp'],A.old['pocklington']).prime)
  assert all(valid(p) for p in tr);candidates=sorted(set(P)|tr)
  for tag,pk in rec.items():
   s=A.C.State(list(pk));r={p:val(s.D,p) for p in candidates if s.D%p==0};self.state[tag]=(pk,s,r);self.rs.update(r)
  # Cut incoming edges into every possible global root/fixed node. Unique ownership is unchanged below the cut.
  adj=defaultdict(list)
  for q,p in tree['owners']:
   if q not in self.rs|fixed:adj[p].append(q)
  seen=set(self.rs);queue=list(seen)
  for p in queue:
   for q in adj[p]:
    assert q not in seen;seen.add(q);queue.append(q);self.kids[p].append(q)
  for p,qq in self.kids.items():qq.sort()
  self.pool=prod(fixed|seen);self.allp=fixed|seen
 @cache
 def off(self,y):return strip(y,self.pool)
 @cache
 def node(self,p,h,m,bad):
  # m=0 all even; 1 at most one Euler, 2 at p, 3 only descended.
  if m==1:return min(self.node(p,h,3,bad),self.node(p,h,2,bad)) if p%4==1 else self.node(p,h,3,bad)
  odd=m==2;step=4 if odd else 2;e=h+((1-h)%4 if odd else h%2);w=B+1
  for _ in range(self.head):
   inp=p**e
   if inp>=w:return w
   y=S(p,e)//(2 if odd else 1)
   if all(y%r for r in bad):
    act=[(q,val(y,q)) for q in self.kids[p] if y%q==0];allc=[self.node(q,v,0,bad) for q,v in act];a=inp*self.off(y)*prod(allc)
    if m==3:a=min([a]+[a//c*self.node(q,v,1,bad) for (q,v),c in zip(act,allc)])
    w=min(w,a)
   e+=step
  return min(w,p**e)
 def lower(self,tag,extra=(),absent=()):
  pk,s,r0=self.state[tag];r=r0|{p:1 for p in extra if p not in r0};assert all(p in self.rs and p not in s.rows for p in extra);ordinary=prod(aff(p,e) for p,e in pk)*prod(aff(p,v+v%2) for p,v in r.items());lo=ordinary if s.fixed_euler else min([ordinary]+[ordinary/aff(p,v+v%2)*aff(p,v+(1-v)%4) for p,v in r.items() if p%4==1]);
  if lo>2:return B+1
  bad=tuple(sorted(set(absent)|{19}|{p for p in (3,5,11,13,17,23,29,31) if p not in r and p not in s.rows and lo*aff(p,1)>2}));assert not set(bad)&(set(r)|set(s.rows))
  costs={p:self.node(p,v,0,bad) for p,v in r.items()};a=s.X*self.off(s.S)*prod(costs.values());return min([a]+[a//c*self.node(p,r[p],1,bad) for p,c in costs.items() if not s.fixed_euler])
 def split(self,tag):
  pk,s,roots=self.state[tag];pool=[p for p in (3,5,11,13) if p in self.rs and p not in s.rows and p not in roots];return all(self.lower(tag,[p for p,v in zip(pool,ms) if v],[p for p,v in zip(pool,ms) if not v])>B for ms in itertools.product((0,1),repeat=len(pool)))
def go():
 rec=load();d=Donor(rec);out={};v=json.loads((H/'Rows.json').read_bytes())
 for tag,row in v.items():
  win=[];whole=d.lower(tag)>B or d.split(tag)
  if not whole:
   for j in row['remain']:
    key=tag+','+str(j)
    if d.lower(key)>B or d.split(key):win.append(j)
  remain=[] if whole else sorted(set(row['remain'])-set(win));out[tag]={'whole_direct':whole,'remain':remain};print(tag,'remain',remain,flush=True)
 if '--save' in sys.argv:(H/'ForestRows.json').write_text(json.dumps(out,indent=1)+'\n')
 else:assert out==json.loads((H/'ForestRows.json').read_bytes())
if __name__=='__main__':assert __debug__;go()
