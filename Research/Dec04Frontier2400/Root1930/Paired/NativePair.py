"""Reconstruct the original unused V2 h6 coordinate and cold check its complete stock tree."""
from pathlib import Path
from hashlib import sha256
import sys,json,gzip,runpy
from functools import lru_cache
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];V=M['Verify'];from BigPrime import PrimeRegistry
assert __debug__;e,x=map(int,sys.argv[1:3]);dec=json.loads((D/'H6Overlay2Receipt.json').read_bytes())['remaining'][str(e)];q=dec[0];assert x in dec[1];k=f'KGe{e}x{x}';f=D/f'{k}Native.json.gz';s=M['seed'](2,6)+f'exact 43534329360652033 {e}\nexact {q} {x}\n';cs={};used=set();make=len(sys.argv)>3;base=G['registry']()
if make:
 t=(W/f'{k}{sys.argv[3]}.v22').read_text()
 for p in W.glob('P[0-9a-f]?????????????.json'):cs.update(json.loads(p.read_bytes())['ecpp'])
else:o=json.loads(gzip.decompress(f.read_bytes()));t=o['tree'];cs=o['ecpp'];assert o['seed']==s
@lru_cache(None)
def reg(p):
 if base(p):return True
 if str(p) in cs and PrimeRegistry({str(p):cs[str(p)]})(p):used.add(str(p));return True
 return False
r=V.verify_summary(s,t,registry=reg,depth_limit=254,collect_open=False);assert r.proved
if make:f.write_bytes(gzip.compress(json.dumps({'seed':s,'tree':t,'ecpp':{p:cs[p] for p in sorted(used)}},separators=(',',':')).encode(),mtime=0))
print(json.dumps({'row':k,'closed':r.closed_leaves,'open':r.open_leaves,'sha256':sha256(f.read_bytes()).hexdigest()}))
