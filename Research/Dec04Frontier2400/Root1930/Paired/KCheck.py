"""Stock-verify a complete h6 root tree with independent exact live-owner splits and actual residual leaves."""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
import gzip,json,runpy,sys,re
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];V=M['Verify'];p=43534329360652033;seed=M['seed'](2,6)
def build(reg):
 B,root=V._seed(seed,reg);table=json.loads((W/'KOwnerDomains.json').read_bytes());cachefile=W/'ValidatedK.json';cache={k:v for k,v in json.loads(cachefile.read_bytes()).items() if v} if cachefile.exists() else {};
 def split(st,z,fn):
  lines=[f'split {z}'];
  for child in V._split(st,V._arithmetic(st),z,B):
   a=V._arithmetic(child);e=dict(child.exact)[z]
   if a.conflict:lines+=['conflict']
   elif a.x*a.d>B:lines+=['size']
   elif a.sigma>2*a.x:lines+=['over']
   else:lines+=fn(child,e)
  return lines
 def full(paths,st,depth):
  s='V22SEED1\nbound 2400\n'+''.join(f'exact {q} {e}\n' for q,e in st.exact);cand=[]
  for f in paths:
   if f.exists():
    t=gzip.decompress(f.read_bytes()).decode() if f.suffix=='.gz' else f.read_text();ls=t.splitlines()
    if ls and 'open' not in ls:cand.append((len(ls),f,t))
  for _,f,t in sorted(cand):
   k=sha256((s+t).encode()).hexdigest()
   if k not in cache:
    try:r=V.verify_summary(s,t,registry=reg,depth_limit=256-depth,collect_open=False);cache[k]=r.proved
    except ValueError as err:cache[k]=False; print('rejected',f.name,str(err),file=sys.stderr,flush=True)
    cachefile.write_text(json.dumps(cache))
   if cache[k]:return t.splitlines()[1:]
  return None
 def first(st,e):
  t=full([D/f'Leaves/H6E{e}.gz',W/f'J6E{e}.v22',W/f'KO6E{e}.v22',W/f'KO6E{e}Patch.v22'],st,1)
  if t is not None:return t
  q=table[str(e)][0];assert reg(q) and V._arithmetic(st).d%q==0
  def second(child,x):
   ls=full([W/f'KGe{e}x{x}{suffix}.v22' for suffix in ('','Repair','End','Patch','Final','RepairFast','RepairPrice')],child,2);return ls if ls is not None else ['open']
  return split(st,q,second)
 return ('\n'.join(['V22CERT1',*split(root,p,first)])+'\n').encode()
def verify(create=False,stage1=False):
 assert __debug__;base=G['registry']();chains={};path=D/('H6Stage1.json.gz' if stage1 else 'H6Grid.json.gz')
 if create:
  for f in W.glob('P[0-9a-f]?????????????.json'):chains.update(json.loads(f.read_bytes())['ecpp'])
 else:
  obj=json.loads(gzip.decompress(path.read_bytes()));b=obj['tree'].encode();chains=obj['ecpp']
 from BigPrime import PrimeRegistry
 @lru_cache(None)
 def reg(t):return (str(t) in chains and PrimeRegistry({str(t):chains[str(t)]})(t)) or base(t)
 if create:b=build(reg);nums=set(re.findall(rb'\b\d{20,}\b',b));chains={k:v for k,v in chains.items() if k.encode() in nums}
 opened={}
 def observe(i,d,st):
  ex=dict(st.exact);e=ex.pop(p);assert ex.pop(19)==30 and ex.pop(G['T'])==2 and ex.pop(G['Q'])==6 and len(ex)==1 and not st.ban and not st.present;z,x=ex.popitem();a=opened.setdefault(e,[z,[]]);assert a[0]==z;a[1].append(x)
 r=V.verify_summary(seed,b.decode(),registry=reg,collect_open=False,open_selector=observe);dom,tail=M['kids']([(19,30),(G['T'],2),(G['Q'],6)],p);assert all(len(ds)==len(set(ds)) for z,ds in opened.values());assert sum(len(ds) for z,ds in opened.values())==r.open_leaves
 if create:path.write_bytes(gzip.compress(json.dumps({'tree':b.decode(),'ecpp':chains},separators=(',',':')).encode(),mtime=0))
 print(json.dumps(dict(key=[19,30],f=2,h=6,status='PROVED' if r.proved else 'OPEN',kind='EXACT_SECOND',closed=r.closed_leaves,open=r.open_leaves,first_domain=dom,first_tail=tail,closed_heights=sorted(set(dom)-set(opened)),remaining=opened,sha256=sha256(b).hexdigest())),flush=True)
if __name__=='__main__':verify(sys.argv[1:]==['--build'],sys.argv[1:]==['--stage1'])
