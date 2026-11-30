"""Explicit set differences against frozen named coordinate tables; no subtraction of unlike axes."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;R=H.parents[2];sys.path.insert(0,str(R/'AstraFinalAfternoon2400/Three'));from Strengthen150 import verify as first;from AuxiliaryTriple150 import run as second;from Audit156 import proof

def run():
    old={(i,j,a) for i,j,a,t in first() if t in ('internal Euler possible','exterior Euler open')}-set(second());assert len(old)==1005;new={(i,int(j),a) for j,ls in json.loads((H/'Local-150-8-45-Tax.json').read_bytes()).items() for i,a in ls};left=old&new;print('150 exact intersection',len(left),'genuinely new',len(old-left),'had reintroduced',len(new-old),flush=True)
    oo={(i,j) for i in range(156) for j in range(46)}-set(proof());nn=set(map(tuple,json.loads((H/'Outer156.json').read_bytes())));U=oo&nn;print('156 exact intersection',len(U),'genuinely new',len(oo-U),'had reintroduced',len(nn-oo),flush=True)
    return {'150_remaining_ija':sorted(left),'156_remaining_ij':sorted(U),'256_remaining_ja':sorted((int(j),d) for j,ls in json.loads((H/'Local-256-11-80-Tax.json').read_bytes()).items() for i,d in ls)}
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);r=json.loads(json.dumps(run()));path=H/'Residuals.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(r,separators=(',',':'))+'\n',encoding='utf8')
    else:assert r==json.loads(path.read_bytes())
