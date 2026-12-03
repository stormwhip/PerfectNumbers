"""Conditional suppression of named and nonlinear Euler roles, exact h72 v6."""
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
FACT=(127,18974257,185181981979,871207608053770672186963075373932247187645768110911)

def authenticated_state():
    assert __debug__ and 6 in spectrum()
    r=registry((HERE/'Packets/H72V6Primes.json',));O.owner_registry=lambda:r
    assert len(set(FACT))==len(FACT) and all(r(p) for p in FACT)
    assert prod(FACT)==R.C.sigma(P,6)
    rows={**seed(72),P:6};X,out,D=E.state(rows);ts=(R.T,R.SECOND[12],P)
    gaps=[rows[p]-R.C.valuation(out,p) for p in ts]
    assert gaps==[11,71,5] and min(ts)>(R.B//X).bit_length()+1
    owners=sorted(p for p in set(O.primes(3000))|set(HINTS)|set(FACT)|{4737847} if D%p==0)
    assert len(owners)==6 and all(r(p) for p in owners)
    return rows,ts,owners,gaps

if __name__=='__main__':
    rows,ts,owners,gaps=authenticated_state()
    z=cost(rows,ts,owners)
    assert z is not None and z[0]>R.B and z[1]<=R.B
    floors=[len(str(v.numerator//v.denominator))-1 for v in z]
    assert floors==[2794,2331]
    print(json.dumps(dict(h=72,exact=[P,6],gaps=gaps,owners=owners,floors=floors,closed=False,
                          euler_can_only_be='unnamed-linear')),flush=True)
