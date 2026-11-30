"""Additional payments triggered only when the parent supplies at least two 3-units."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Check import *
L=5000003
# Distinct endpoints: the weights are intentionally modest and rounded downward to whole bits.
EDGES=[(97,240813217,10),(103,217081,10),(127,17347717,10)]
def tierprice():
 M,out=price(L);K=L*L;prices=[M[n]//M[n-1] for n in range(1,857)]; assert len(set(t for p,t,w in EDGES))==len(EDGES)
 for p,t,w in EDGES:
  assert prime64(p) and p%3==1 and bad%p and gcd((p**9-1)//(p-1),bad)==1
  assert prime64(t) and A%t and bad%t and t%3==1 and (p**6+p**3+1)%t==0
  if gcd(t*t+t+1,bad)==1:
   assert t>L and K**32<< (out[t]+32*w)<=t**64 # maintains large supplier K; ignore incoming for simplicity
  # An absent payment is not charged; when paid t is present and must supply or have an even exponent >=4.
  assert 2**(out[t]+32*w)<=t**128
  n=p**6;assert n<K and n in prices;prices.remove(n);prices.append(min(K,n<<w))
 # First 856 truncation could omit other sub-K prices. Check the cutoff is K; all unused units cost at least K, and the raised ones are clipped to K.
 assert M[856]//M[855]==K
 return [1,*accumulate(sorted(prices),int.__mul__)]

if __name__=='__main__':
 assert __debug__;full_domain();M=tierprice()
 sys.path.insert(0,str(HERE.parents[1]/'UnifiedEvening2400/E/Deep3'));import DeepPrefix as d
 d.tariff=lambda:M
 if '--openssl' in sys.argv:
  from FastMod import pp
  for a in (2,3,5):assert pp(a,2*3**775-2,2*3**775-1)==pow(a,2*3**775-2,2*3**775-1)
  d.pow=lambda a,e,n:pow(a,e,n) if e.bit_length()<64 else pp(a,e,n)
 for s in range(759,776):
  H=horizon(s,M);print(s,H,flush=True);assert H==({774:7,775:4400956}.get(s,0))
  if H:d.scan(s,R,H)
 print('PASS inner 759..775; first unclosed cap',horizon(776,M),flush=True)
