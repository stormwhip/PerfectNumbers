"""Stock, cap-preserving proof of the whole original h4 cell: authenticated base and all 21 leaves."""
from pathlib import Path
import json,sys,gzip,runpy,re
from functools import lru_cache
from hashlib import sha256
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];V=M['Verify'];src=D/'H4Complete.json.gz';base=G['registry']();a=147136328051;q=121350421711;seed=M['seed'](2,4);data=json.loads(gzip.decompress((D/'H4Grid.json.gz').read_bytes()));prior=json.loads(gzip.decompress((D/'H4Overlay.json.gz').read_bytes()));b=data['tree'];bh=sha256(b.encode()).hexdigest();assert bh==prior['base_sha256'];pinned=dict(prior['pairs']);assert len(pinned)==18;chains={**data['ecpp'],**prior['ecpp']};make='--make' in sys.argv[1:];extra={};
if make:
 for f in W.glob('P[0-9a-f]?????????????.json'):chains.update(json.loads(f.read_bytes())['ecpp'])
 for k in ['JGe2x2','JGe8x2','JGe40x2']:
  f=W/f'{k}Final.v22';f=f if f.exists() else W/f'{k}DirectFinal.v22'
  extra[k]=f.read_text()
 nums=set(re.findall(r'\b\d{20,}\b',' '.join(extra.values())));ec={k:v for k,v in chains.items() if k in nums and k not in data['ecpp'] and k not in prior['ecpp']}
else:
 o=json.loads(gzip.decompress(src.read_bytes()));assert o['base_sha256']==bh and o['overlay_sha256']==sha256((D/'H4Overlay.json.gz').read_bytes()).hexdigest();ec=o['ecpp'];extra=o['pairs']
assert set(extra)=={'JGe2x2','JGe8x2','JGe40x2'} and not set(pinned)&set(extra);pairs={**pinned,**extra};chains={**data['ecpp'],**prior['ecpp'],**ec}
from BigPrime import PrimeRegistry
@lru_cache(None)
def reg(q):return (str(q) in chains and PrimeRegistry({str(q):chains[str(q)]})(q)) or base(q)
assert __debug__;op=[];root=V.verify_summary(seed,b,registry=reg,collect_open=False,open_selector=lambda i,d,s:op.append((d,s)));assert len(op)==root.open_leaves==21;closed=root.closed_leaves;used=set();digs={}
for depth,s in op:
 ex=dict(s.exact);assert not s.ban and not s.present and depth==2;e,x=ex[a],ex[q];k=f'JGe{e}x{x}';ss=seed+f'exact {a} {e}\nexact {q} {x}\n';assert V._seed(ss,reg)[1]==s and k not in used;t=pairs[k];r=V.verify_summary(ss,t,registry=reg,depth_limit=256-depth,collect_open=False);assert r.proved;closed+=r.closed_leaves;used.add(k);digs[k]=sha256(t.encode()).hexdigest()
assert used==set(pairs);oh=sha256((D/'H4Overlay.json.gz').read_bytes()).hexdigest()
if make:src.write_bytes(gzip.compress(json.dumps({'base_sha256':bh,'overlay_sha256':oh,'ecpp':ec,'pairs':extra},separators=(',',':')).encode(),mtime=0))
print(json.dumps({'key':[19,30],'f':2,'h':4,'kind':'EXACT_SECOND','status':'PROVED','open':0,'closed':closed,'resolved_pairs':len(used),'base_tree_sha256':bh,'sha256':sha256(src.read_bytes()).hexdigest(),'pair_sha256':digs},sort_keys=True))
