"""Regenerate compressed optional factor and primality hints after Explore9{,Factors,Tree}."""
import json,gzip
from pathlib import Path
from sympy import isprime,factorint
from math import prod
P=Path(__file__).resolve().parent
hints=json.loads((P/'Explore9-hints.json').read_bytes()); tree=json.loads((P/'Seven9Tree.json').read_bytes()); pc={}
def collect(p):
 if p<=10**9 or str(p) in pc:return
 ds={int(z):int(e) for z,e in factorint(p-1,limit=100000).items() if isprime(z)}
 if prod(z**e for z,e in ds.items())**2<=p:ds={int(z):int(e) for z,e in factorint(p-1).items()};assert all(isprime(z) for z in ds)
 for z in ds:collect(z)
 pc[str(p)]=ds
def walk(t):
 if isinstance(t,dict):
  for z in t.get('factors',[]):collect(z)
  for x in t.values():walk(x)
for fs in hints.values():
 for z in fs:collect(z)
walk(tree)
raw=json.dumps({'hints':hints,'pc':pc,'tree':tree},sort_keys=True,separators=(',',':')).encode();(P/'Seven9.json.gz').write_bytes(gzip.compress(raw,mtime=0));print('factor certificates',len(pc),'raw bytes',len(raw))
