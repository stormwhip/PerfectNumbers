"""Substitute the improved ordered leakage into the same third-row refund, never multiply refunded charges."""
from pathlib import Path
import json,sys
from math import gcd,isqrt,prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Subrows import rough,candidates,scale,hs
from Root31Coupled import iroot
from Root31Arithmetic import B,val

def run(den,num):
 src=json.loads((HERE/f'Root31Coupled{den}_{num}.json').read_bytes());out={}
 for row in src:
  h=row['h'];A,Z,rs=rough(h);p=max(rs);ds=candidates(h)[0];win=[];lo=B+1
  for e,L,D in ds:
   H=scale(h,e,D)
   if row['ok'] and Z>1:
    # From product of unlabelled emissions after column refund. Integer lower bound of rational power.
    W=iroot(Z**num,den)//(2*31**2*p**(e-val(A,p)));H=max(H,W)
   n=L*H;lo=min(lo,n)
   if n>B:win.append(e)
  out[str(h)]={'floor':len(str(lo))-1,'win':sorted(win)}
 print(out);return out
if __name__=='__main__':
 assert __debug__;den,num=map(int,sys.argv[1:3]);o=run(den,num);f=HERE/f'Root31Vector{den}_{num}.json'
 if '--save' in sys.argv:f.write_text(json.dumps(o,indent=1)+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==o
