"""Search prices at the open x18 v137 states; stdout is diagnostic only."""
import itertools
import json
from pathlib import Path
import sys
from functools import cache
from Scope import HERE, PAIRED, BASE, V, cases
from BigPrime import PrimeRegistry
sys.path.insert(0, str(PAIRED))
from BanCost import cost, T
W=HERE/'Work'
pool=json.loads((W/'HistoricalRegistry.json').read_bytes())

@cache
def reg(p):
    k=str(p)
    return BASE(p) or k in pool and PrimeRegistry({k:pool[k]})(p)

T.O.owner_registry=lambda:reg
for name,s,_ in cases():
    if name not in sys.argv[1:]:continue
    B,st=V._seed(s,reg);ar=V._arithmetic(st);row=dict(st.exact)
    cap=(B//ar.x).bit_length()+1
    ts=tuple(p for p,e in st.exact if p>cap and ar.sigma%p**e!=0)
    pp=set(map(int,(W/f'{name}.probe-allow').read_text().split()))|set(map(int,(W/f'{name}.probe-hints').read_text().split()))
    hs=sorted(p for p in pp if ar.d%p==0 and reg(p))
    for ht in (hs,[p for p in hs if p<2**64],[]):
        r=cost(row,ts,hints=ht)
        if r is None: print(name,'UNKNOWN',ht,flush=True);continue
        a,b,z=r; fl=lambda n:len(str(n.numerator//n.denominator))-1
        print(json.dumps(dict(cell=name, targets=ts,hints=ht,floors=[fl(a),fl(b)],closed=min(a,b)>B,diag=z)),flush=True)
        if min(a,b)>B:break
