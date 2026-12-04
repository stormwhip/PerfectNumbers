"""h16 P2 fixed-Euler secondary heights with full Q+1 factors."""
import sys,json
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H16 import setup,P,Q,F,G,E,O,R,registry,test

F1=(2,17,48023,1649538185421798288009894232979164334804118693205399319038979119831)
F2=(3,61,1237,1861)


def ready():
    p,s,c,b=setup();here=Path(__file__).resolve().parent
    r=registry((here/'H16Primes.json',here/'H16EulerPrimes.json'));O.owner_registry=lambda:r
    assert all(r(p) for p in (*F1,*F2)) and prod(F1)==Q+1 and R.C.sigma(Q,2)%prod(F2)==0
    return p,s,c,b,(*F,*G,*F1,*F2)

if __name__=='__main__':
    p,s,c,b,h=ready();print(json.dumps(b),flush=True)
    for e in map(int,sys.argv[1:]):
        assert e in b['spectrum'];z=test(c,Q,e,h,(P,));print(json.dumps(dict(scope=[12,16,P,2,Q,e],**z)),flush=True)
