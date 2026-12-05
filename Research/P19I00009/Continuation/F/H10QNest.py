"""h10 under P2/P8 split Q=1,2,4 using all complete known Q outputs."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,P,Q,F,G1,G2,E,O,R,registry,exact_split,test
from H10Eight import ready,J
from H10Low import Z2,Z3
from H10Fixed import fixed

Z4=(11,541,207521,4939958531037041,77666446399715436140363275430392186515392594985532281184922772574759511272711577371)


def low(k,e):
    assert k in (2,8) and e in (1,2,4)
    if k==8:p,a,h=ready()
    else:_,_,_,_,p,a=setup();h=(*F,*G1,*G2)
    assert e in a['spectrum']
    d=Path(__file__).resolve().parent;rr=registry(tuple(d/n for n in ('H10Primes.json','H54NestedPrimes.json','H10LowPrimes.json','H10Q4Primes.json')));O.owner_registry=lambda:rr
    for i,f in ((1,Z2),(2,Z3),(4,Z4)):
        assert all(rr(q) for q in f) and prod(f)==R.C.sigma(Q,i)
    z={1:Z2,2:Z3,4:Z4}[e][-1];r={**p,Q:e};s=exact_split(r,z,E.split(r,z));return r,z,s,(*h,*Z2,*Z3,*Z4)

if __name__=='__main__':
    k,e=map(int,sys.argv[1:3]);r,z,s,h=low(k,e);print(json.dumps(s),flush=True)
    for j in map(int,sys.argv[3:]):
        assert j in s['spectrum'];a=fixed({**r,z:j},h,(P,Q,z)) if e==1 else test(r,z,j,h,(P,Q));print(json.dumps(dict(scope=[12,10,P,k,Q,e,z,j],**a)),flush=True)
