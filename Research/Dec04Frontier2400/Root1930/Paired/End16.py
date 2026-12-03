"""Strict child replacement only at six named authenticated 137-cut open rows of the original partial packets."""
from pathlib import Path
import sys,json,gzip,runpy,hashlib
from functools import lru_cache
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];V=M['Verify'];base=G['registry']();from BigPrime import PrimeRegistry
sys.path.insert(0,str(D));from BanCost import cost,T;make='--make' in sys.argv;rows=[(16,4),(16,12),(16,16),(16,18),(18,12),(18,18)];f=D/'End16.json.gz';cs={};used=set();stats={};out={}
if make:
 for p in W.glob('P[0-9a-f]?????????????.json'):cs.update(json.loads(p.read_bytes())['ecpp'])
else:o=json.loads(gzip.decompress(f.read_bytes()));cs=o['ecpp'];out=o['rows']
@lru_cache(None)
def reg(p):
 if base(p):return True
 if str(p) in cs and PrimeRegistry({str(p):cs[str(p)]})(p):used.add(str(p));return True
 return False
T.O.owner_registry=lambda:reg;assert __debug__
for x,y in rows:
 k=f'KGe16x{x}I{y}';parent=json.loads(gzip.decompress((D/f'KGe16x{x}Partial.json.gz').read_bytes()))['proof'];assert parent[0:3]==['s',137,'I'] and parent[3][str(y)]==['?'];s=M['seed'](2,6)+f'exact 43534329360652033 16\nexact 187304926621 {x}\nexact 137 {y}\n';B,st=V._seed(s,reg);cnt=0;pv=[]
 def check(t,ss,depth):
  r=V.verify_summary(ss,t,registry=reg,depth_limit=256-depth,collect_open=False);assert r.proved;return r.closed_leaves
 if (x,y) in ((16,4),(16,12),(18,12)):
  if make:out[k]=['n',(W/(k+'EndExtreme.v22')).read_text()]
  assert out[k][0]=='n';cnt=check(out[k][1],s,3)
 else:
  if make:z=json.loads((W/'SixteenLastDomain.json').read_bytes())[k][0];parts={};out[k]=['s',z,parts]
  else:_,z,parts=out[k]
  assert out[k][0]=='s' and reg(z);seen=set()
  for ch in V._split(st,V._arithmetic(st),z,B):
   a=V._arithmetic(ch);j=dict(ch.exact)[z];ss=s+f'exact {z} {j}\n'
   if a.conflict or a.x*a.d>B or a.sigma>2*a.x:continue
   assert V._seed(ss,reg)[1]==ch;n=k+'D'+str(j);jj=str(j);seen.add(jj)
   if make:
    hint=W/(n+'BanCost.json');parts[jj]=['c',json.loads(hint.read_bytes())] if hint.exists() else ['n',(W/(n+'.v22')).read_text()]
   mode,v=parts[jj]
   if mode=='n':cnt+=check(v,ss,4)
   else:assert mode=='c';hi,lo,_=cost(dict(ch.exact),tuple(v[0]),hints=v[1]);assert min(hi,lo)>B;pv.append(j)
  assert seen==set(parts)
 stats[k]=[cnt,pv]
assert set(out)==set(stats)
if make:f.write_bytes(gzip.compress(json.dumps({'rows':out,'ecpp':{p:cs[p] for p in sorted(used)}},separators=(',',':')).encode(),mtime=0))
print(json.dumps({'closed_only':stats,'sha':hashlib.sha256(f.read_bytes()).hexdigest()}))
