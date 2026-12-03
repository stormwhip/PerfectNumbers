"""Exact fixed receiver with positive deficit and missing supply, using only finite affordable odd orders. No probabilistic exclusion."""
import sys,json
from pathlib import Path
from math import prod,isqrt
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Many import T,S,B,vp,anchor
from Frontier import compute

def scan(rows):
 if sum(e%2 for e in rows.values())!=1:return []
 X=prod(p**e for p,e in rows.items());out=prod((p**(e+1)-1)//(p-1) for p,e in rows.items());cap=B//X
 # If d>1 and d|p-1, any base r delivering this order satisfies r mod p in the exact-order roots.
 # Complete CRT field roots for prime power p in this packet; no search over probable r needed when every root is too large.
 from PairPrice import roots
 found=[]
 for p,e in rows.items():
  dlt=e-vp(out,p)
  if not dlt>0 or p<=cap.bit_length()+1:continue
  ceiling=0;qord=0
  for d in range(3,cap.bit_length()+2,2):
   if (p-1)%d or 3**(d-1)>cap:continue
   qord+=1
   for r in roots(p,d,1):
    # distinct positive bases r+kp can furnish the same prime at this order.
    if r<3 or r%2==0:r+=p*(1 if r%2==0 else 2)
    if r**(d-1)<=cap:ceiling=1;break
   if ceiling:break
  if not ceiling:found.append((p,e,dlt,qord))
 return found

def main():
 for f,hs in compute().items():
  for h in hs:
   rows={19:30,T:f,S[f]:h};v=scan(rows)
   if v:print('cell',f,h,v,flush=True)
 rep=json.loads((H.parent/'Root1930/Paired/H6Overlay2Receipt.json').read_bytes());
 for a,(p,es) in rep['remaining'].items():
  for e in es:
   v=scan({19:30,T:2,S[2]:6,anchor:int(a),p:e})
   if v:print('h6',a,p,e,v,flush=True)
if __name__=='__main__':main()
