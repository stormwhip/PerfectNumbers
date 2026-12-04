"""Diagnostic exact child prices, including trial-certified or ECPP owner hints."""
import json
import sys
from functools import cache
from Scope import HERE, PAIRED, BASE, V
from BigPrime import PrimeRegistry
sys.path.insert(0,str(PAIRED))
from BanCost import cost,T
W=HERE/'Work'; pool=json.loads((W/'HistoricalRegistry.json').read_bytes())
@cache
def reg(p):
    k=str(p)
    return BASE(p) or k in pool and PrimeRegistry({k:pool[k]})(p)
T.O.owner_registry=lambda:reg
for name in sys.argv[1:]:
    B,st=V._seed((W/f'{name}.seed').read_text(),reg);a=V._arithmetic(st);r=dict(st.exact)
    cap=(B//a.x).bit_length()+1
    ts=tuple(p for p,e in st.exact if p>cap and a.sigma%p**e!=0)
    hints=set(map(int,pool))
    for suffix in ('hints','allow'):hints.update(map(int,(W/f'{name}.{suffix}').read_text().split()))
    hs=sorted(p for p in hints if a.d%p==0 and reg(p))
    z=cost(r,ts,hints=hs)
    if z is None: print(name,'UNKNOWN',flush=True);continue
    hi,lo,meta=z
    print(json.dumps(dict(name=name,targets=ts,hints=hs,floors=[len(str(v.numerator//v.denominator))-1 for v in (hi,lo)],closed=min(hi,lo)>B,diag=meta)),flush=True)
