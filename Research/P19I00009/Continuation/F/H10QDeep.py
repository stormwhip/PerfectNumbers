"""Exact verified support refinements for h10 P8/P2 minimum Q children."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10QNest import low,P,Q,E,O,R,registry,exact_split,test,fixed

G12=(7,7,726012672182460407113411175801716613347)
G14=(5,61,174901,25702811,92972381)
G21=(2,7,23,17029,155921,503453,6535838567)
G22=(3,31755463)
G24=(62638235299411590154292565996833030791452834288355002475385025655791832327412042883618321084806550795453978461,)


def ready(p,q):
    r,z,s,h=low(p,q);assert q in (1,2)
    d=Path(__file__).resolve().parent;rg=registry(tuple(d/n for n in ('H10Primes.json','H54NestedPrimes.json','H10LowPrimes.json','H10Q4Primes.json','H10QDeepPrimes.json')));O.owner_registry=lambda:rg
    assert all(rg(x) for x in (*G12,*G14,*G21,*G22,*G24))
    for j,l in ((2,G12),(4,G14)) if q==1 else ((1,G21),(2,G22),(4,G24)):
        a=R.C.sigma(z,j);assert (a==prod(l) if l in (G12,G21,G24) else a%prod(l)==0)
    return r,z,s,(*h,*G12,*G14,*G21,*G22,*G24)

if __name__=='__main__':
    p,q=map(int,sys.argv[1:3]);r,z,s,h=ready(p,q);print(json.dumps(s),flush=True)
    for j in map(int,sys.argv[3:]):
        assert j in s['spectrum'];w={**r,z:j};a=fixed(w,h,(P,Q,z)) if any(i%2 for i in w.values()) else test(r,z,j,h,(P,Q));print(json.dumps(dict(scope=[12,10,P,p,Q,q,z,j],**a)),flush=True)
        if not a['closed'] and (q,j) in ((1,2),(2,4)):
            y=(G12 if q==1 else G24)[-1];t=exact_split(w,y,E.split(w,y));print(json.dumps(dict(tertiary=t)),flush=True)
