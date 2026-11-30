"""Generate n-1 proof hints recursively; optional, not a proof dependency."""
from pathlib import Path
import json,sys
from math import prod
import sympy as s
P=Path(__file__).resolve().parent
ns=set();cachefile=P/'prime.json';hints={int(n):d for n,d in json.loads(cachefile.read_text()).items()} if cachefile.exists() else {}
def walk(t):
 if not isinstance(t,dict):return
 if 'next' in t:
  for node in t['next'].values():walk(node)
  return
 for ds,node in t['row'].values():ns.update(ds);walk(node)
for fn in sys.argv[1:]:walk(json.loads((P/fn).read_text()))
def add(n):
 if n<10**8 or n in hints:return
 d=s.factorint(n-1,limit=400000);fs={int(x):int(h) for x,h in d.items() if s.isprime(x)}
 if prod(x**h for x,h in fs.items())**2<=n:
  try:
   import requests
   db=requests.get('https://factordb.com/api',params={'query':str(n-1)},timeout=5).json();fs.update({int(x):int(h) for x,h in db['factors'] if (n-1)%int(x)**int(h)==0 and s.isprime(int(x))})
  except Exception:pass
  if prod(x**h for x,h in fs.items())**2<=n:
   d=s.factorint(n-1);fs={int(x):int(h) for x,h in d.items()};print('full',n,flush=True)
 hints[n]=fs
 for x in fs:add(x)
for n in sorted(ns):
 add(n)
 if len(hints)%16==0:cachefile.write_text(json.dumps(hints,separators=(',',':')))
(P/'prime.json').write_text(json.dumps(hints,separators=(',',':')));print('prime records',len(hints))
