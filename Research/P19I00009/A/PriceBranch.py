"""Exploratory exact forced-pivot split prices on otherwise open h6 seeds."""
from functools import cache
import json
from pathlib import Path
import sys
from Scope import HERE, PAIRED, BASE, V, cases
from BigPrime import PrimeRegistry
sys.path.insert(0,str(PAIRED))
from BanCost import cost,T
W=HERE/'Work'; pool=json.loads((W/'HistoricalRegistry.json').read_bytes())
@cache
def reg(p):
    k=str(p)
    return BASE(p) or k in pool and PrimeRegistry({k:pool[k]})(p)
T.O.owner_registry=lambda:reg
for name,ps in (k.split(':') for k in sys.argv[1:]):
    p=int(ps)
    s=next((text for k,text,_ in cases() if k==name), None)
    if s is None:s=(W/f'{name}.seed').read_text()
    b,st=V._seed(s,reg);a=V._arithmetic(st)
    hints=set(map(int,pool))
    for suffix in ('hints','allow'):hints.update(map(int,(W/f'{name}.{suffix}').read_text().split()))
    for child in V._split(st,a,p,b):
        x=V._arithmetic(child);j=dict(child.exact)[p]
        if x.conflict or x.x*x.d>b or x.sigma>2*x.x:continue
        cap=(b//x.x).bit_length()+1
        ts=tuple(q for q,e in child.exact if q>cap and x.sigma%q**e!=0)
        if not ts:continue
        hs=sorted(q for q in hints if x.d%q==0 and reg(q))
        z=cost(dict(child.exact),ts,hints=hs)
        if z is None: print(name,j,'UNKNOWN',flush=True);continue
        hi,lo,m=z
        print(json.dumps(dict(name=name,pivot=p,valuation=j,targets=ts,hints=hs,floors=[len(str(t.numerator//t.denominator))-1 for t in (hi,lo)],closed=min(hi,lo)>b,diag=m)),flush=True)
