"""Verify exact h6 pairs by splitting a forced third pivot; recheck stock daughters or ManyTargets cost at remaining daughters."""
from pathlib import Path
import sys,runpy,json,gzip,re
from hashlib import sha256
from functools import lru_cache
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));V=G['M']['Verify'];base=G['registry']();sys.path.insert(0,str(D.parent/'LeadCells'));from ManyH6 import O,R,state,cost
from BigPrime import PrimeRegistry
k=sys.argv[1];make='--make' in sys.argv;assert k in {'KGe4x1','KGe4x6','KGe10x6','KGe12x1','KGe12x2','KGe12x4','KGe12x10','KGe12x12','KGe16x1','KGe16x2','KGe18x1'};f=D/f'{k}Hybrid.json.gz';root=G['M']['seed'](2,6);a=43534329360652033;e,x=map(int,k.removeprefix('KGe').split('x'));br=json.loads((D/'H6Overlay2Receipt.json').read_bytes())['remaining'];q=br[str(e)][0];assert x in br[str(e)][1];seed=root+f'exact {a} {e}\nexact {q} {x}\n';cs={};
if make:
 for p in W.glob('P[0-9a-f]?????????????.json'):cs.update(json.loads(p.read_bytes())['ecpp'])
 domain='KEndDomains.json' if e in (4,10) else 'KMidDomains.json';z,ds,tail=json.loads((W/domain).read_bytes())[k];pfx='T' if e in (4,10) else 'M';parts={}
else:o=json.loads(gzip.decompress(f.read_bytes()));z=o['z'];parts=o['parts'];cs=o['ecpp']
used=set()
@lru_cache(None)
def reg(p):
 if base(p):return True
 if str(p) in cs and PrimeRegistry({str(p):cs[str(p)]})(p):used.add(str(p));return True
 return False
O.owner_registry=lambda:reg;B,st=V._seed(seed,reg);live=[];native=0;hi_list={};fail=[]
for child in V._split(st,V._arithmetic(st),z,B):
 r=dict(child.exact);y=r[z];a0=V._arithmetic(child)
 if a0.conflict or a0.x*a0.d>B or a0.sigma>2*a0.x:continue
 live.append(str(y));s=seed+f'exact {z} {y}\n';assert V._seed(s,reg)[1]==child
 if make:
  options=[]
  for ext in ['ZFinal','ECMK','KLNextFast','KLNext','MidLocalFast','MidLocal','DeepK','Fast','TargetFast','EndFast','End','Target','']:
   p=W/f'{k}{pfx}{y}{ext}.v22'
   if p.exists():
    t=p.read_text()
    if t and 'open' not in t.splitlines():options.append(t)
  for t in sorted(options,key=len):
   try:w=V.verify_summary(s,t,registry=reg,depth_limit=253,collect_open=False)
   except ValueError:continue
   if w.proved:parts[str(y)]=['native',t];break
  if str(y) not in parts:
   X,out,d=state(r);cap=B//X;g={p:h-R.C.valuation(out,p) for p,h in r.items() if h>R.C.valuation(out,p) and p>cap.bit_length()+1};ts=sorted(g,key=lambda p:p**g[p],reverse=True)[:3];parts[str(y)]=['cost',ts]
   if k=='KGe18x1' and y in (4,6):
    ts=sorted(g,key=lambda p:p**g[p],reverse=True)[:4];hints=[3,11,13,43,11587,9196633,61552543088978676153189824677109668951] if y==4 else [];parts[str(y)]=['owner_cost',[ts,hints]]
 mode,data=parts[str(y)]
 if mode=='native':
  w=V.verify_summary(s,data,registry=reg,depth_limit=253,collect_open=False);assert w.proved;native+=w.closed_leaves
 else:
  assert mode in ('cost','owner_cost');targets,hints=(data,[]) if mode=='cost' else data;hi,lo,_=cost(r,tuple(targets),hints=hints);b=min(hi,lo);hi_list[y]=len(str(b.numerator//b.denominator))-1
  if b<=B:fail.append(y)
assert set(parts)==set(live);print(json.dumps({'pair':k,'native_closed':native,'third_slices':len(live),'priced_floors':hi_list,'actual_remaining':fail}),flush=True)
if not fail and make:f.write_bytes(gzip.compress(json.dumps({'z':z,'parts':parts,'ecpp':{p:cs[p] for p in used}},separators=(',',':')).encode(),mtime=0))
if not make:assert not fail
