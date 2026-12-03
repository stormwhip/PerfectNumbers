"""Independent exact-pair certificates strictly inside the residual of frozen h6 overlay v2."""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
import runpy,json,sys,gzip,re
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];V=M['Verify'];src=D/'H6Extra.json.gz';base=G['registry']();root=M['seed'](2,6);a=43534329360652033;rr=json.loads((D/'H6Overlay2Receipt.json').read_bytes());assert sha256((D/'H6Overlay2.json.gz').read_bytes()).hexdigest()==rr['packet_sha256'];rem={int(e):(p,xs) for e,(p,xs) in rr['remaining'].items()};chains={};pairs={};make='--make' in sys.argv
if make:
 for f in W.glob('P[0-9a-f]?????????????.json'):chains.update(json.loads(f.read_bytes())['ecpp'])
else:
 o=json.loads(gzip.decompress(src.read_bytes()));assert o['prior']==rr['packet_sha256'];chains=o['ecpp'];pairs=o['trees']
from BigPrime import PrimeRegistry
@lru_cache(None)
def reg(q):return base(q) or (str(q) in chains and PrimeRegistry({str(q):chains[str(q)]})(q))
res={};seen=set();total=0
for e,(p,xs) in rem.items():
 for x in xs:
  s=root+f'exact {a} {e}\nexact {p} {x}\n';k=f'KGe{e}x{x}';opts=[]
  if make:
   for suf in ['Final','Direct','SmallK','Local','LowFast']:
    f=W/f'{k}{suf}.v22'
    if f.exists():
     t=f.read_text()
     if 'open' not in t.splitlines():opts.append(t)
  elif k in pairs:opts=[pairs[k]]
  for t in sorted(opts,key=len):
   try:r=V.verify_summary(s,t,registry=reg,depth_limit=254,collect_open=False)
   except ValueError:
    if not make:raise
    continue
   assert r.proved;seen.add(k);pairs[k]=t;res[k]={'q':p,'e':e,'x':x,'closed':r.closed_leaves,'sha256':sha256(t.encode()).hexdigest()};total+=r.closed_leaves;break
assert seen==set(pairs) and seen;assert __debug__
if make:
 ns=set(re.findall(r'\b\d{20,}\b',' '.join(pairs.values())));ec={k:v for k,v in chains.items() if k in ns};src.write_bytes(gzip.compress(json.dumps({'prior':rr['packet_sha256'],'trees':pairs,'ecpp':ec},separators=(',',':')).encode(),mtime=0))
print(json.dumps(dict(kind='EXACT_PAIRS',key=[19,30],f=2,h=6,prior_packet=rr['packet_sha256'],extra_accepted=res,remaining_after_verified_parent=rr['open']-len(seen),extra_closed_leaves=total,sha256=sha256(src.read_bytes()).hexdigest()),sort_keys=True))
