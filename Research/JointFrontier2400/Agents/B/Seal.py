"""Strict six-cell receipt. No discovery dependency; exact domains, no missing imports or fallback."""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent));from Split import *
import hashlib,time
BASE=('6,50','44,24','4,50','50,8','44,20','16,40')
FILES={'4,50':'Partial4x50.json','50,8':'Deep50x8.json','44,20':'Deep44x20.json','16,40':'Deep16x40.json'}
@cache
def gethint(mode):return donor(7) if mode=='archive' else hints()

def check(names):
 assert __debug__;E.source();U0=E.basic();ss={n:(r,l) for n,r,l in states(7)};assert len(ss)==544 and len(BASE)==len(set(BASE))==6 and set(BASE)<=set(ss);stats=[]
 for n in names:
  assert n in BASE;start=time.monotonic();rows,l=ss[n];h=128 if n=='44,24' else 64;vs,es,cert=gethint('archive' if n=='6,50' else 'donor');seen,prime=loadbook({'ecpp':cert});st=C.State(rows);assert all(prime(z) for z,f in rows);assert not st.conflict;rs,ed=graph(st,vs,es,l);C.validate_forest(st,rs,ed,h,prime);nr=ne=0
  if n in BASE[:2]:
   out=test(st,rs,ed,h,l,U0);assert all(w>2400 for u,v,w in out);count={'price_leaves':1,'slices':len(out),'floor':min(w for u,v,w in out),'rows':len(rs),'edges':len(ed)}
  else:
   record=json.loads((H/FILES[n]).read_bytes());counts={'split':0,'direct':0,'forest':0,'price/cut':0,'intermediate':0,'tail':0};mins=[]
   def walk(extra,node):
    assert node['cell']==n and node['head']==h;z=node['pivot'];got=split(n,h,z,False,extra);assert all(got[a]==node[a] for a in got);children=node.get('child',{});assert {str(f) for f in got['open']}==set(children);counts['split']+=1;counts['tail']+=1
    for f,typ,w in got['out']:
     if f in got['open']:counts['intermediate']+=1;walk((*extra,(z,f)),children[str(f)])
     else:
      counts[typ]+=1
      if w is not None:mins.append(w)
   walk((),record);count=dict(counts,min_bound_floor=min(mins,default=None))
  stats.append([n,count]);print('PASS',n,count,'seconds',round(time.monotonic()-start),flush=True)
 if len(names)==6:
  assert set(names)==set(BASE);print('PASS 544 - 6 = 538 residual projection cells; no key/shard credit')
 return stats
if __name__=='__main__':check(sys.argv[1:] or BASE)
