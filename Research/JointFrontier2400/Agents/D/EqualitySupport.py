"""No foreign code imported. Audit equality premise for concrete V14 solver pools only."""
import io,zipfile,json,sys,hashlib,math
from pathlib import Path
assert __debug__
raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()=='5d0db163efdae1ccde24914fd6e4f193a34cc15ac5267f183ae4298d19f2a950'
z=zipfile.ZipFile(io.BytesIO(raw)); v=zipfile.ZipFile(io.BytesIO(z.read('08_VERSION_BUNDLES/OPN_DEFERRED_LIFT_CLOSURE_V14_BUNDLE.zip')))
from fractions import Fraction
I=lambda p,e:Fraction(p**(e+1)-1,(p-1)*p**e)
assert I(2,1)*I(3,1)==2 # perfect 6, illustrates ONLY that full-product >=2 is not a valid generic exclusion
for E in (49,51):
 ds=json.loads(v.read(f'OPN_V14/certificates/E{E}_factor_cache.json'))['factorizations']; labels={r['source'] for r in ds}|{int(p) for r in ds for p in r['factorization']}|{p for p in range(3,56,2) if all(p%d for d in range(2,math.isqrt(p)+1))};s=labels.copy();sizes=[len(s)]
 while s:
  pool=math.prod(s)
  def fits(p,e):
   n=(p**(e+1)-1)//(p-1)//(2 if e%2 else 1)
   while (g:=math.gcd(n,pool))>1:n//=g
   return n==1
  t={p for p in s if any(fits(p,e) for e in range(1,56) if e%2==0 or (p%4==1 and e%4==1))}
  if t==s:break
  s=t;sizes.append(len(s))
 print(E,'pool iterations',sizes,'final',sorted(s)); distinct_cap=math.prod(max(p**e for e in range(1,56) if (not e%2 or (p%4==1 and e%4==1)) and fits(p,e)) for p in s);print('independent distinct-cap floor',len(str(distinct_cap))-1);assert distinct_cap<10**1500
 # Any true equality has all complete odd blocks supported in s. Distinct bottom rows
 # cost local defect plus lift at 3 (bounded by E and v3(N), respectively).
 from functools import cache
 def role(p,e):
  n=e+1;w=n;kap=0
  for q in range(2,n+1):
   if w%q:continue
   a=0
   while w%q==0:w//=q;a+=1
   if q%2 and q!=p and pow(p,n,q)==1:kap+=a
  u=(p**(e+1)-1)//(p-1);c=0
  while u%3==0:u//=3;c+=1
  return e-2*kap,c
 roles={};special=[]
 for p in s-{3}:
  for e in range(1,56):
   if (e%2 and (e%4!=1 or p%4!=1)) or not fits(p,e):continue
   d,c=role(p,e);power=p**e
   if e%2:special.append((d,c,power));continue
   assert d>=0 and d+c>0
   roles[d,c]=max(roles.get((d,c),1),power)
 @cache
 def bound(b,j):return max([1]+[v*bound(b-d,j-c) for (d,c),v in roles.items() if d<=b and c<=j]);
 upper=max(3**e*v*bound(E-role(3,e)[0]-d,e-c) for e in range(0,56,2) if fits(3,e) for d,c,v in special if role(3,e)[0]+d<=E and c<=e)
 print('equality bound floor',len(str(upper))-1,flush=True);assert upper<10**1500
