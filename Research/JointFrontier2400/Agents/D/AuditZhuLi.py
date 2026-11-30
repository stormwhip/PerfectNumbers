"""Independent arithmetic-only audit. Supply original Zenodo ZIP as argv[1]. Never import archive code."""
import hashlib,io,json,math,sys,zipfile
from pathlib import Path
assert __debug__
raw=Path(sys.argv[1]).read_bytes(); assert hashlib.sha256(raw).hexdigest()=='5d0db163efdae1ccde24914fd6e4f193a34cc15ac5267f183ae4298d19f2a950'
outer=zipfile.ZipFile(io.BytesIO(raw));inner=zipfile.ZipFile(io.BytesIO(outer.read('08_VERSION_BUNDLES/OPN_DEFERRED_LIFT_CLOSURE_V14_BUNDLE.zip')))
def get(n):return json.loads(inner.read('OPN_V14/certificates/'+n+'.json'))
done=set(); doc=get('OPN_E49_E51_V14_PRIME_CERTIFICATES')
for r in sorted(doc['certificates'],key=lambda v:v['n']):
 n=r['n'];assert n not in done and n>=2
 if r['type'] in ('base','trial'):assert all(n%i for i in range(2,math.isqrt(n)+1))
 else:
  assert r['type']=='lucas';a=r['base'];fs={int(k):v for k,v in r['factors_n_minus_1'].items()}; assert all(k in done and v>=1 for k,v in fs.items()) and math.prod(k**v for k,v in fs.items())==n-1
  assert pow(a,n-1,n)==1 and all(math.gcd(pow(a,(n-1)//p,n)-1,n)==1 for p in fs)
 done.add(n)
print('prime certificates',len(done));assert len(done)==554
for E,K in [(49,151),(51,348)]:
 ds=get('E%d_factor_cache'%E);assert len(ds['factorizations'])==K;labels=set()
 for r in ds['factorizations']:
  p,e=r['source'],r['exponent']; fac={int(k):v for k,v in r['factorization'].items()}; assert set(fac)<=done and all(v>=1 for v in fac.values());labels.update(fac)
  assert r['kind'] in ('O','Q') and e>0 and ((e%4,p%4)==(1,1) if r['kind']=='Q' else not e%2); u=(p**(e+1)-1)//(p-1)//(2 if r['kind']=='Q' else 1)
  assert u==int(r['value'])==math.prod(k**v for k,v in fac.items())
 assert labels==set(ds['distinct_factor_primes']);print('E',E,'validated factor rows',K,'distinct labels',len(labels))
print('ARITHMETIC ONLY: no grammar completeness or traversal claim')
