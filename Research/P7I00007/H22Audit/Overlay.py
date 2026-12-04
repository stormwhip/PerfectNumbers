"""Audit a three-present h22 support overlay; never edit the earlier packet.
Entry points: SupportCheck for individual certified scopes, main() for merging
proven subdomains into an independently verified baseline's open set.
"""
from pathlib import Path
from math import gcd,prod
import sys,json,argparse
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Check as C,Lookahead as L

class SupportCheck(C.Check):
 def scope(self,b):
  if isinstance(b,str):return super().scope(b)
  return b[1],b[2]
 def walk(self,b,tail,t,arcs=None):
  if isinstance(b,str):b=(b,*map(frozenset,C.support[b]))
  group,pr,ab=b;assert group in C.support and pr.isdisjoint(ab);exact=dict(C.rootrows+tail);assert len(exact)==len(C.rootrows)+len(tail)
  for p,e in tail:assert p>2 and self.prime(p) and C.ordinary(p) and type(e) is int and e>=2 and e%2==0 and p not in ab
  tag=t[0]
  if tag=='support':
   assert len(t)==4;_,p,pos,neg=t;assert type(p) is int and p in L.SMALL and p not in exact and p not in pr|ab and self.prime(p) and C.ordinary(p)
   self.stats['support']+=1
   self.walk((group,pr|{p},ab),tail,pos,arcs);self.walk((group,pr,ab|{p}),tail,neg,arcs);return
  if tag in ('banconflict','banforest','bansplit'):
   assert len(t)=={'banconflict':2,'banforest':4,'bansplit':6}[tag];roots=t[1];assert len(roots)==len(set(roots));X=prod(p**e for p,e in exact.items());S=prod(C.sigma(p,e) for p,e in exact.items());D=C.outside(S,prod(exact))
   assert all(type(p) is int and p>2 and self.prime(p) and C.ordinary(p) and p not in exact and (D%p==0 or p in pr) for p in roots)
   forced={p:max(1,C.val(D,p)) for p in set(roots)|pr if p not in exact};self.stats[tag]+=1
   if tag=='banconflict':
    con=(X*D>C.B or S>2*X or gcd(prod(ab),S)>1 or any(S%p**(e+1)==0 for p,e in exact.items()) or bool(pr&ab))
    assert con or L.excludes(exact,forced,ab),(group,tail,pr,ab);return
   more=t[-1];assert type(more) is list and len(set(more))==len(more) and not set(more)&ab
   bans=L.verify_deductions(exact,forced,ab,ab|set(more));assert not bans&pr
   alias=['forest' if tag=='banforest' else 'split',*t[1:-1]]
   # Packet deductions are local witnesses. They remain true below this node,
   # but the producer may recompute its child without them. The parent forest
   # alone uses these deductions; restore inherited hypotheses for its children.
   if tag=='banforest':return super().walk((group,pr,frozenset(bans)),tail,alias,arcs)
   alias[4]=[[e,['overlay-child',b,ch]] for e,ch in alias[4]]
   return super().walk((group,pr,frozenset(bans)),tail,alias,arcs)
  if tag=='overlay-child':
   # Only internally manufactured wrappers are valid in a raw packet.
   assert len(t)==3 and isinstance(t[1],tuple) and isinstance(t[1][1],frozenset)
   return self.walk(t[1],tail,t[2],arcs)
  if tag=='open':assert t==['open'];self.opens.append((group,tail,tuple(sorted(pr)),tuple(sorted(ab))));self.stats['open']+=1;return
  return super().walk(b,tail,t,arcs)

def labelbase(c,base):
 C.prerequisites(c,False);domain=base['trees'];assert set(domain)==set(C.support)
 for b,grp in domain.items():
  assert set(grp)=={str(x) for x in range(2,60,2)}
  for x,t in grp.items():c.walk(b,((C.Z,int(x)),),t,base['arcs'])
 return set(c.opens)

def merge(base,*overlay_packets):
 # Overlay precision can be coarser than baseline: a completely closed region
 # removes all nested baseline open leaves, never cousins. A partial overlay
 # is independently reported, never subtracted as a closed region.
 a=C.Check(base['ecpp'],base.get('pock',{}));opens=labelbase(a,base)
 ec=dict(base['ecpp']);pk=dict(base.get('pock',{}))
 for overlay in overlay_packets:ec.update(overlay.get('ecpp',{}));pk.update(overlay.get('pock',{}))
 c=SupportCheck(ec,pk);C.prerequisites(c,False);fully=[];entries=set()
 for overlay in overlay_packets:
  for item in overlay['entries']:
   assert len(item) in (2,3);b,path,t=['3',*item] if len(item)==2 else item;assert b in C.support
   tail=tuple((p,e) for p,e in path);idx=b,tail;assert idx not in entries and tail and tail[0][0]==C.Z and tail[0][1] in range(2,60,2);entries.add(idx)
   # Whole initial scopes may already be closed by an evolving baseline.
   assert len(tail)==1 or any(g==b and op[:len(tail)]==tail for g,op in opens),'overlay not anchored to an unresolved prefix'
   k=len(c.opens);c.walk(b,tail,t,overlay.get('arcs'))
   if k==len(c.opens):fully.append(idx)
 rem=sorted((b,op) for b,op in opens if not any(b==g and op[:len(tail)]==tail for g,tail in fully));return dict(entries=len(entries),closed_overlay_prefixes=fully,baseline_open=len(opens),remaining_count=len(rem),remaining_baseline_paths=rem,overlay_open=c.opens,counts=c.stats,proved=not rem)

def main():
 from hashlib import sha256
 a=argparse.ArgumentParser();a.add_argument('overlay',type=Path,nargs='+');a.add_argument('--baseline',type=Path,default=C.up/'Packet.json.gz');a.add_argument('--require-closed',action='store_true');a.add_argument('--upstream',action='store_true');args=a.parse_args()
 paths=[args.baseline,*args.overlay];ds=[];hashes=[]
 for p in paths:
  z=p.read_bytes();ds.append(json.loads(C.gzip.decompress(z) if p.suffix=='.gz' else z,object_pairs_hook=C.unique));hashes.append(sha256(z).hexdigest())
 if args.upstream:C.runpy.run_path(str(C.project/'H22/Replay.py'),run_name='__main__')
 result=merge(*ds);result['input_sha256']=hashes;print(json.dumps(result));assert not args.require_closed or result['proved'],'unverified or open h=22 domain'
if __name__=='__main__':assert __debug__;main()
