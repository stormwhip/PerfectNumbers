"""Incremental discovery with integer trial factors, preserved certificate hints and cached polynomial output rows."""
from Ordered import *
import Ordered,Explore
ps=tuple(int(p) for p in s.primerange(3,5000));db={k:set(v) for k,v in Explore._extras.items()}
for packet in OUT.glob('orderhints*.json'):
 for k,vv in json.loads(packet.read_text()).items():db.setdefault(k,set()).update(vv)
def unpack(t):
 if not isinstance(t,dict):return
 if 'next' in t:
  for ch in t['next'].values():unpack(ch)
 else:
  p=t['p']
  for h,(ds,ch) in t['row'].items():db.setdefault(f'{p}:{h}',set()).update(ds);unpack(ch)
for f in list(OUT.glob('Ord*.json'))+list(OUT.glob('Color*-*.json'))+[OUT/n for n in ['in.json','out.json','linout115from3.json','small13.json','small97.json']]:
 try:unpack(json.loads(f.read_text()))
 except (ValueError,KeyError):continue
@cache
def fast(p,h):
 n=sig(p,h);ff=set(db.get(f'{p}:{h}',set()));ff.update(x for x in ps if n%x==0);nn=n
 for x in [2,7,*ff]:
  while nn%x==0:nn//=x
 if s.isprime(nn):ff.add(nn)
 if os.environ.get('ORD_TRIAL') and nn>1 and not s.isprime(nn):
  for d in s.divisors(h+1):
   if d<=1:continue
   # Use divisibility in a divisor sub-output; cheaper than factoring the full geometric integer.
   m=(p**d-1)//(p-1)
   for a in [2,7,*ff]:
    while m%a==0:m//=a
   if m>1 and s.isprime(m):ff.add(m)
 return tuple(sorted(x for x in ff if x not in (2,7) and A%x))
Ordered.factors=fast
if __name__=='__main__':
 for r in (map(int,sys.argv[2:]) if len(sys.argv)>2 else (p for p in P0 if p<=73)):make(r,int(sys.argv[1]),'net')
