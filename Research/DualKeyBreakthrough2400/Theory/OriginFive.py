"""Euler=5: exact Fort Knox size of its ordinary suppliers disjointly from fixed blocks."""
from pathlib import Path
import sys,json
from math import gcd,isqrt
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from RealAxis import X,D,B,p,s,root

def run(f):
 tab=json.loads((H/f'AlphaTail{f}.json').read_bytes());res={};R=10**11+1
 # If q=5 or 17, an ordinary supplier of q must have r=1 mod 2q. LTE gives flow v_q(h+1).
 # Root31 and 3229 supply neither 5 nor 17 from these precise exponents.
 for q in (5,17):
  assert gcd(q,D*X)==1 and ((p**269-1)//(p-1)*(s**103-1)//(s-1))%q
  upper=50001;items=[]
  for r in range(2*q+1,upper,2*q):
   if r in (7,11,19,p,s,q) or any(r%j==0 for j in range(2,isqrt(r)+1)):continue
   inc=q-1
   while r**inc<=upper**(q-1):items.append(r**inc);inc*=q
  items+= [upper**(q-1)]*tab['alpha_le'];items.sort();cur=1;low=[1]
  for x in items[:tab['alpha_le']]:cur*=x;low.append(cur)
  rs=[]
  for a in tab['small_q_live'][str(q)]:
   # Let d be 5- or 17-flow from mother-block suppliers; all of these have r>=R and are ordinary.
   # For an internal supplier with k>=1, h>=q^k-1, c<=min(h,floor(log_r Z)).
   # permit spending its original D layers for all k at once. For external units use exact low[] table.
   # Internal q-supply can be cheap (!) when enough prepaid multiplicity. Require target power only if no internal units: compare both via split.
   # General safe strategy: remove D entirely on internal supplier input lower; intersect independent external-tax bound.
   # In fact a unit from any r>=R costs at least R^(q-1), exceeding every replacement upper placeholder.
   # Internal units can be bought with precharged r^c, but the aggregate of D is just D.
   # If d units lie inside D, their total raw mass >=R^((q-1)*d).
   # Thus their excess above the prepaid D is >=max(1,R^((q-1)*d)/D).
   # External units are on disjoint supports, and their joint raw mass >=low[a-d].
   if any(X*q**a*low[a-d]*max(D,R**((q-1)*d))<=B for d in range(a+1)):rs.append(a)
  res[q]=rs
 return res
if __name__=='__main__':
 assert __debug__;res=run(12);f=H/'OriginFive.json';out={str(k):v for k,v in res.items()}
 if '--record' in sys.argv:f.write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf8')
 else:assert out==json.loads(f.read_bytes())
 print(out)
