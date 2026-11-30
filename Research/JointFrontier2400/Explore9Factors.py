"""Optional discovery only: short degree-four cyclotomic blocks."""
from LeadSeven import A,v7,sigma
from pathlib import Path
from math import prod
from sympy import factorint,isprime
import json
root=Path(__file__).resolve().parent
rows=json.loads((root/'Explore9-live.json').read_bytes());hints={};survivors=[]
for key,fs in rows.items():
 q=int(key);u=v7(sigma(q,9));fs=set(fs);add=[]
 def ok():return q**9*prod(fs)**2>10**55*7**(2*(u+sum(v7(t*t+t+1) for t in fs if t%7 in (2,4))))
 for n in (q+1,q**4-q**3+q*q-q+1,q**4+q**3+q*q+q+1):
  for p in factorint(n,limit=30000):
   p=int(p)
   if p%2 and p!=7 and p not in fs and A%p and isprime(p):add.append(p);fs.add(p)
  if ok():break
 if add:hints[key]=add
 if not ok():survivors.append(q)
(root/'Explore9-hints.json').write_text(json.dumps(hints)); print('remaining',sorted(survivors),flush=True)
