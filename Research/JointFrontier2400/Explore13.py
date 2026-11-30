"""Optional local discovery of divisor hints; not part of trusted arithmetic."""
from pathlib import Path
import json,sympy as s
from math import prod
from LeadSeven import A,v7,sigma
P=Path(__file__).resolve().parent
small=list(s.primerange(3,200000)); hints={}; cert={}; survivors=[]
def pc(p):
    if p<10**12 or str(p) in cert:return
    fs=s.factorint(p-1,limit=20000); d={int(t):int(e) for t,e in fs.items() if s.isprime(t)}
    if prod(t**e for t,e in d.items())**2<=p:raise ValueError('n-1 incomplete')
    for t in d:pc(t)
    cert[str(p)]=d
for q in s.primerange(5,200000):
    if q%4!=1:continue
    S=sigma(q,13);u=v7(S);budget=10**55*7**(2*u)
    if q**13>budget or S%19==0 or (S*q)%15==0:continue
    fs={p for p in small if p!=7 and S%p==0 and A%p}; ok=lambda:q**13*prod(fs)**2>budget*7**(2*sum(v7(p*p+p+1) for p in fs if p%7 in (2,4)))
    if ok():continue
    add=[]
    for n in (int(s.cyclotomic_poly(7,q)),int(s.cyclotomic_poly(14,q))):
        if ok():break
        for t in s.factorint(n,limit=100000):
            t=int(t)
            if t in fs or t==7 or A%t==0 or not s.isprime(t):continue
            try:pc(t)
            except ValueError:continue
            fs.add(t);add.append(t)
            if ok():break
    if add:hints[str(q)]=add
    if not ok():survivors.append(q)
(P/'Seven13.json').write_text(json.dumps(dict(hints=hints,factors=cert,survivors=survivors),sort_keys=True,indent=2)+'\n',encoding='utf8');print('remaining',survivors)
