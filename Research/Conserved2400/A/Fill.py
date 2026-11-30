"""Optional discovery only: fetch hints for already unresolved individual rows."""
from pathlib import Path
import json,sys,requests,sympy as s
P=Path(__file__).resolve().parent;fn=P/'extra.json';extra=json.loads(fn.read_text()) if fn.exists() else {};rows=set()
def visit(n,path):
 if n is None:rows.update(path);return
 if n is True:return
 for f,(d,v) in n['row'].items():visit(v,path+[(n['p'],int(f))])
for name in sys.argv[1:]:
 for f in P.glob(name):visit(json.loads(f.read_text()),[])
for p,h in sorted(rows):
 k=f'{p}:{h}';n=(p**(h+1)-1)//(p-1)
 if k in extra:continue
 try:
  ans=requests.get('https://factordb.com/api',params={'query':str(n)},timeout=10).json();d=sorted(int(x) for x,e in ans['factors'] if n%int(x)==0 and s.isprime(int(x)))
 except Exception as err:print(err,flush=True);continue
 extra[k]=d;print(k,len(d),flush=True);fn.write_text(json.dumps(extra,separators=(',',':')))
