"""Concurrent read-only lookup for exact missing row factors, never an acceptance criterion."""
from OrderFast import *
import requests
from concurrent.futures import ThreadPoolExecutor,as_completed
fs={};notes=OUT/(sys.argv[2] if len(sys.argv)>2 else 'orderhints.json');old=json.loads(notes.read_text()) if notes.exists() else {}
def path(t,rows):
 if t is None:
  for p,h,ds in rows:
   k=f'{p}:{h}';n=sig(p,h)
   for x in [2,7,*ds]:
    while n%x==0:n//=x
   if n>1 and k not in old:fs[k]=sig(p,h)
 elif isinstance(t,dict):
  for h,(ds,v) in t['row'].items():path(v,rows+[(t['p'],int(h),ds)])
for f in OUT.glob(sys.argv[1]):path(json.loads(f.read_text()),[])
print('unresolved row queries',len(fs),flush=True)
def q(k,n):
 try:
  ans=requests.get('https://factordb.com/api',params={'query':str(n)},timeout=12).json();return k,[int(x) for x,e in ans['factors'] if n%int(x)==0 and s.isprime(int(x))]
 except Exception:return k,None
with ThreadPoolExecutor(max_workers=8) as e:
 fut=[e.submit(q,k,n) for k,n in fs.items()]
 for i,z in enumerate(as_completed(fut)):
  k,d=z.result()
  if d is not None:old[k]=d
  if i%20==0:notes.write_text(json.dumps(old,separators=(',',':')));print(i,flush=True)
notes.write_text(json.dumps(old,separators=(',',':')))
