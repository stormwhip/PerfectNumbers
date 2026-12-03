"""Replay a stock base tree then replace only exactly identified open leaves by independently stock-closed subtrees.
The join is semantic: every matching seed includes all exact, ban, present premises and consumes root-relative depth.
No need to rescan the old closed rows once per addition. Returns the exact smaller remainder.
"""
import json,gzip,runpy,re,sys
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];V=M['Verify'];
def check(h,make=False,revision=1):
 assert revision in (1,2);version='' if revision==1 else '2'
 assert __debug__ and h in (4,6);base=G['registry']();fixed=D/f'H{h}Grid.json.gz';data=json.loads(gzip.decompress(fixed.read_bytes()));anchor=G['piv'][h];seed=M['seed'](2,h);path=D/f'H{h}Overlay{version}.json.gz';b=data['tree'];bh=sha256(b.encode()).hexdigest();reservoir=dict(data['ecpp']);pairs={};
 if make:
  for f in W.glob('P[0-9a-f]?????????????.json'):reservoir.update(json.loads(f.read_bytes())['ecpp'])
 else:
  o=json.loads(gzip.decompress(path.read_bytes()));assert bh==o['base_sha256'];reservoir.update(o['ecpp']);pairs.update(o['pairs'])
 from BigPrime import PrimeRegistry
 @lru_cache(None)
 def reg(p):return (str(p) in reservoir and PrimeRegistry({str(p):reservoir[str(p)]})(p)) or base(p)
 opens=[];r=V.verify_summary(seed,b,registry=reg,collect_open=False,open_selector=lambda i,dp,s:opens.append((i,dp,s)));assert r.open_leaves==len(opens);new={};residual={};extra=0;digest_by_pair={};
 for i,depth,s in opens:
  tmp=dict(s.exact);assert tmp.pop(19)==30 and tmp.pop(G['T'])==2 and tmp.pop(G['Q'])==h;e=tmp.pop(anchor);assert len(tmp)==1 and not s.ban and not s.present and depth==2;q,x=tmp.popitem();k=('J' if h==4 else 'K')+f'Ge{e}x{x}';ss=seed+f'exact {anchor} {e}\nexact {q} {x}\n';assert V._seed(ss,reg)[1]==s
  if make:
   cands=[]
   for ext in ('','Final','Local','LowFast','Low','Own','Repair','End','RepairFast','RepairPrice','OwnFast','EndFast','EndPatch'):
    f=W/f'{k}{ext}.v22'
    if f.exists():
     z=f.read_text();
     if z and 'open' not in z.splitlines():cands.append(z)
   for tree in sorted(cands,key=len):
    try:out=V.verify_summary(ss,tree,registry=reg,depth_limit=256-depth,collect_open=False)
    except ValueError:continue
    if out.proved:pairs[k]=tree;break
  if k not in pairs:residual.setdefault(e,[q,[]])[1].append(x);continue
  t=pairs[k];out=V.verify_summary(ss,t,registry=reg,depth_limit=256-depth,collect_open=False);assert out.proved and out.open_leaves==0;new[k]=t;extra+=out.closed_leaves;digest_by_pair[k]=sha256(t.encode()).hexdigest()
 assert set(new)==set(pairs);oldsum=len(opens);left=sum(len(v[1]) for v in residual.values());assert left+len(new)==oldsum
 if make:
  nums=set(re.findall(r'\b\d{20,}\b',' '.join(new.values())));ch={k:v for k,v in reservoir.items() if k in nums and k not in data['ecpp']};path.write_bytes(gzip.compress(json.dumps({'base_sha256':bh,'ecpp':ch,'pairs':new},separators=(',',':')).encode(),mtime=0))
 print(json.dumps(dict(key=[19,30],f=2,h=h,status='OPEN' if left else 'PROVED',base_tree_sha256=bh,new_closed_pairs=len(new),new_native_leaves=extra,closed=r.closed_leaves+extra,open=left,remaining=residual,closed_pairs=digest_by_pair,packet_sha256=sha256(path.read_bytes()).hexdigest())),flush=True)
if __name__=='__main__':check(int(sys.argv[1]),'--make' in sys.argv[2:],2 if '--v2' in sys.argv[2:] else 1)
