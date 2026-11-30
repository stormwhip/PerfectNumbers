"""Produce exact per-coordinate arithmetic floors (rather than collapsing each method to its worst coordinate)."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Vector import iroot,rough,candidates,scale,B,val
from functools import cache
@cache
def collateral(Z,num,den):return iroot(Z**num,den)
def run():
 out={};params=[(25,13),(47,24)];cs=[json.loads((HERE/f'Root31Coupled{d}_{n}.json').read_bytes()) for d,n in params]
 for j,h in enumerate([4,6,130,150,172,178,192,222,240,250,280,282]):
  A,Z,rs=rough(h);p=max(rs);e0=val(A,p);ds=candidates(h)[0];vals={};base=max([1]+[collateral(Z,n,d)//(2*31**2) for (d,n),c in zip(params,cs) if c[j]['ok']]);assert all(c[j]['h']==h for c in cs)
  for e,L,D in ds:
   H=max(scale(h,e,D),base//p**(e-e0));N=L*H;vals[e]=None if N>B else len(str(N))-1
  out[str(h)]=vals
 return out
if __name__=='__main__':
 assert __debug__;z=run();f=HERE/'Root31Ablate.json';print([(h,min(v for v in d.values() if v is not None)) for h,d in z.items()]);
 if '--save' in sys.argv:f.write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==json.loads(json.dumps(z))
