"""Independent one-pass/stabilized closure caps, no author code executed."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile
from math import prod,gcd
import sys,json
from VerifyFixed import sg
src=Path(sys.argv[1]).read_bytes();assert sha256(src).hexdigest()=='5d0db163efdae1ccde24914fd6e4f193a34cc15ac5267f183ae4298d19f2a950'
z=ZipFile(BytesIO(src));v=ZipFile(BytesIO(z.read('08_VERSION_BUNDLES/OPN_DEFERRED_LIFT_CLOSURE_V14_BUNDLE.zip')))
for E in (49,51):
 raw=json.loads(v.read(f'OPN_V14/certificates/E{E}_factor_cache.json'))['factorizations'];labs={r['source'] for r in raw}|{int(k) for r in raw for k in r['factorization']}|{3,5,7,11,13,17,19,23,29,31,37,41,43,47,53}
 # Lift a squarefree-support divisor to supported valuations by repeated squaring.
 # If gcd(n,P)=g, the divisors gcd(n,g^(2^j)) square to the full g-smooth part.
 def fits(n,P):
  g=gcd(n,P)
  while g<n:
   h=gcd(n,g*g)
   if h==g:return False
   g=h
  return True
 options={p:[(p**e,sg(p,e)//(2 if e%2 else 1)) for e in range(1,56) if not e%2 or (e%4==1 and p%4==1)] for p in labs};sizes=[]
 while True:
  sizes.append(len(options));P=prod(options);remain={p:[(power,S) for power,S in rows if fits(S,P)] for p,rows in options.items()};remain={p:rows for p,rows in remain.items() if rows}
  if len(remain)==len(options):break
  options=remain
 Ncap=prod(max(power for power,_ in rows) for rows in remain.values());print(E,sizes,'floor',len(str(Ncap))-1);assert Ncap<10**1500
