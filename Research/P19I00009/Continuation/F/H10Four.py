"""h10 P4 exact full sigma split and mandatory largest support."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,P,C,Q,F,G1,G2,E,O,R,registry,exact_split,test
from H14Eight import price

F4=(61,244381,5115661,2729365201,495540051491,19995763959866673596569589291,2681943006550163881277562578181031051180696694333640601481)
K=F4[-1]


def ready():
    p,a,x,b,y,c=setup();assert 4 in a['spectrum']
    d=Path(__file__).resolve().parent;rr=registry((d/'H10Primes.json',d/'H54NestedPrimes.json',d/'H10FourPrimes.json'));O.owner_registry=lambda:rr
    assert all(rr(q) for q in F4) and prod(F4)==R.C.sigma(P,4)
    r={**p,P:4};s=exact_split(r,K,E.split(r,K));return r,s,(*F,*G1,*G2,*F4)

if __name__=='__main__':
    p,s,h=ready();print(json.dumps(s),flush=True)
    for e in map(int,sys.argv[1:]):
        w={**p,K:e} if e else p;assert not e or e in s['spectrum'];q=test(p,K,e,h,(P,)) if e else price(w,h)
        print(json.dumps(dict(scope=[12,10,P,4,*([K,e] if e else [])],**q)),flush=True)
