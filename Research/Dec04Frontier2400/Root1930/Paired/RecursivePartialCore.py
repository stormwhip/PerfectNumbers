"""Cold h6 hybrid with explicitly authenticated recursive pivots; true stock leaves or fully priced proof only."""
from pathlib import Path
import sys,runpy,json,gzip,re
from hashlib import sha256
from functools import lru_cache
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));V=G['M']['Verify'];base=G['registry']();sys.path.insert(0,str(D.parent/'LeadCells'));from ManyH6 import O,R,state,cost
from BigPrime import PrimeRegistry
k=sys.argv[1];assert k in ('KGe4x6','KGe12x1','KGe12x12','KGe16x1');e,x=map(int,k[3:].split('x'));make='--make' in sys.argv;f=D/f'{k}Recursive.json.gz';q=json.loads((D/'H6Overlay2Receipt.json').read_bytes())['remaining'][str(e)][0];seed=G['M']['seed'](2,6)+f'exact 43534329360652033 {e}\nexact {q} {x}\n';cs={};used=set();floors={};stats=[0,0];missing=[];tabs=[]
if make:
 for p in W.glob('P[0-9a-f]?????????????.json'):cs.update(json.loads(p.read_bytes())['ecpp'])
 for nm,pfx in [('KEndDomains','T'),('KMidDomains','M'),('Other4Domains','P'),('KLast4Domain','L'),('K4FinalDomain','G'),('K12x12Domain','F'),('K12x12EndDomain','G'),('K4DeepDomain','H')]:tabs.append((json.loads((W/f'{nm}.json').read_bytes()),pfx))
else:o=json.loads(gzip.decompress(f.read_bytes()));cs=o['ecpp'];tree=o['proof']
@lru_cache(None)
def reg(p):
 if base(p):return True
 if str(p) in cs and PrimeRegistry({str(p):cs[str(p)]})(p):used.add(str(p));return True
 return False
O.owner_registry=lambda:reg

def walk(name,s,depth,entry=None):
 B,st=V._seed(s,reg);r=dict(st.exact)
 if make:
  can=[]
  for sf in ['K4X','Silver','Final','Late4','Euler12','Other4','K4Late','Decisive','ZFinal','Single','KNewFast','KNew','KLNextFast','KLNext','MidLocalFast','MidLocal','FinalMid','DeepK','TargetFast','EndFast','Target','End','']:
   p=W/f'{name}{sf}.v22'
   if p.exists():
    t=p.read_text()
    if t and 'open' not in t.splitlines():can.append(t)
  for t in sorted(can,key=len):
   try:rr=V.verify_summary(s,t,registry=reg,depth_limit=256-depth,collect_open=False)
   except ValueError:continue
   if rr.proved:stats[0]+=rr.closed_leaves;return ['n',t]
  hint=W/f'{name}RichCost.json';caps=[]
  if hint.exists():caps.append(json.loads(hint.read_bytes()))
  X,out,_=state(r);g={p:h-R.C.valuation(out,p) for p,h in r.items() if p>(B//X).bit_length()+1 and h>R.C.valuation(out,p)};zz=sorted(g,key=lambda p:p**g[p],reverse=True)[:3];caps.append([zz,[]]);
  for ts,hs in caps:
   a,b,_=cost(r,tuple(ts),hints=hs);v=min(a,b)
   if v>B:floors[name]=len(str(v.numerator//v.denominator))-1;return ['c',ts,hs]
  opts=[(dom[name][0],pfx) for dom,pfx in tabs if name in dom]
  if not opts:missing.append(name);return ['?']
  z,pfx=opts[0];entries={}
 else:
  if entry[0]=='?':missing.append(name);return
  if entry[0]=='n':rr=V.verify_summary(s,entry[1],registry=reg,depth_limit=256-depth,collect_open=False);assert rr.proved;stats[0]+=rr.closed_leaves;return
  if entry[0]=='c':hi,lo,_=cost(r,tuple(entry[1]),hints=entry[2]);b=min(hi,lo);assert b>B;floors[name]=len(str(b.numerator//b.denominator))-1;return
  assert entry[0]=='s';z,pfx,entries=entry[1:];assert pfx in ['T','M','P','L','G','F','H'];
 assert reg(z);seen=set()
 for ch in V._split(st,V._arithmetic(st),z,B):
  a=V._arithmetic(ch);y=dict(ch.exact)[z];
  if a.conflict or a.x*a.d>B or a.sigma>2*a.x:stats[1]+=1;continue
  ss=s+f'exact {z} {y}\n';assert V._seed(ss,reg)[1]==ch;yy=str(y);seen.add(yy)
  if make:entries[yy]=walk(name+pfx+yy,ss,depth+1)
  else:walk(name+pfx+yy,ss,depth+1,entries[yy])
 assert seen==set(entries);return ['s',z,pfx,entries]
assert __debug__;tree=walk(k,seed,2,None if make else tree)
if make:f.write_bytes(gzip.compress(json.dumps({'proof':tree,'ecpp':{p:cs[p] for p in used}},separators=(',',':')).encode(),mtime=0))
print(json.dumps({'row':k,'native':stats,'prices':floors,'missing':missing,'closed':not missing}),flush=True)
