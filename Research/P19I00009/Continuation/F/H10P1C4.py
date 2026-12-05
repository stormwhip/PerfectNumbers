"""Exact h10 P1/C4 fixed Euler factor support and mandatory split."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,P,C,E,O,R,registry,exact_split,F,G1,G2
from H10Fixed import fixed

H=(5,41,691,22717519619475092747118073811216910572279076971)


def ready():
    p,a,x,s,y,c=setup();assert 4 in s['spectrum'];d=Path(__file__).resolve().parent
    rg=registry(tuple(d/n for n in ('H10Primes.json','H54NestedPrimes.json','H10P1C4Primes.json')));O.owner_registry=lambda:rg
    assert all(rg(a) for a in H) and prod(H)==R.C.sigma(C,4)
    r={**x,C:4};z=H[-1];t=exact_split(r,z,E.split(r,z));return r,z,t,(*F,*G1,*G2,*H)

if __name__=='__main__':
    r,z,t,h=ready();print(json.dumps(t),flush=True)
    for j in map(int,sys.argv[1:]):
        assert not j or j in t['spectrum'];x={**r,z:j} if j else r;v=fixed(x,h,(P,C,z));print(json.dumps(dict(scope=[12,10,P,1,C,4,z,j],**v)),flush=True)
