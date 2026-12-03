"""Exact complete-sigma pricing, h72 owner height twelve only."""
import json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE,E,O,R,registry,seed
from Emitter78 import HINTS
from H72 import spectrum
from Linear import cost

HERE=Path(__file__).resolve().parent
P=BASE[1]
FACT=(13,25745632823,255318596209,385431100148803544695845697745864143,
      4588826607824103262306305101661500046950830868392135083091775974020957449708928069137)

def evaluate():
    assert __debug__ and 12 in spectrum()
    r=registry((HERE/'Packets/H72V12Primes.json',));O.owner_registry=lambda:r
    assert len(set(FACT))==len(FACT) and all(r(p) for p in FACT)
    assert prod(FACT)==R.C.sigma(P,12)
    rows={**seed(72),P:12};X,out,D=E.state(rows);ts=(R.T,R.SECOND[12],P)
    gaps=[rows[p]-R.C.valuation(out,p) for p in ts]
    assert min(ts)>(R.B//X).bit_length()+1 and all(g>0 for g in gaps)
    assert r(4737847) and D%4737847==0
    owners=sorted(p for p in set(O.primes(3000))|set(HINTS)|set(FACT)|{4737847} if D%p==0)
    assert all(r(p) for p in owners)
    z=cost(rows,ts,owners)
    return dict(h=72,exact=[P,12],gaps=gaps,owners=owners,
                floors=None if z is None else [len(str(v.numerator//v.denominator))-1 for v in z],
                closed=bool(z is not None and min(z)>R.B),
                named_or_nonlinear_excluded=bool(z is not None and z[0]>R.B))

if __name__=='__main__':
    result=evaluate()
    print(json.dumps(result),flush=True)
    if '--check' in sys.argv:assert result['closed']
