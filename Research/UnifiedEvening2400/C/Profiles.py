"""Exact transport cuts when the sharp source-count minimum is attained."""
from itertools import product,combinations
from math import gcd,prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SquarePairs import P,H,CAP
BASE=Path(__file__).parent

def run(h,cap,cert,k):
    raw=json.loads((BASE/cert).read_text()); U=[361*d['J_regular'] for d in raw['blocks']];ns=[]
    for p,a in zip(P,h):
        n=(p**(a+1)-1)//(p-1)
        for q in P:
            while n%q==0:n//=q
        ns.append(n)
    assert all(gcd(a,b)==1 for a,b in combinations(ns,2))
    X=prod(p**a for p,a in zip(P,h)); E=prod(p**a for p,a in zip(P,cap)); L=X*prod(ns)
    lower=(E*L+2*10**2400-1)//(2*10**2400)
    choices=[v for v in product(range(k+1),repeat=4) if sum(v)==k]
    kept=[v for v in choices if prod(u**a for u,a in zip(U,v))>=lower]
    return dict(k=k,exact_J_floor=lower,raw=len(choices),kept=len(kept),excluded=[v for v in choices if v not in kept])
if __name__=='__main__':
    assert __debug__;print(json.dumps([run(H,CAP,'AllFull.json',5),run((222,18,22,6),(222,17,21,5),'Fourth.json',2)],indent=2))
