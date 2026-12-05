"""Exact h10 primary split and two fully factored minimum children."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H18 import test
from H22 import E,O,R,S,seed,registry,exact_split

F=(23,39165545768153953831,1533581097468486062252155831669)
G1=(2,5,434827,46826536721,7531790042701)
G2=(3,19,397,188707,126436024459,5250336082939,829663883279532668722402777)
P,C,Q=F[-1],G1[-1],G2[-1]


def setup():
    assert __debug__;here=Path(__file__).resolve().parent
    r=registry((here/'H10Primes.json',here/'H54NestedPrimes.json'));O.owner_registry=lambda:r
    assert all(r(p) for p in (*F,*G1,*G2)) and prod(F)==R.C.sigma(S,10)
    assert prod(G1)==R.C.sigma(P,1) and prod(G2)==R.C.sigma(P,2)
    p=seed(10);a=exact_split(p,P,E.split(p,P));assert {1,2}<=set(a['spectrum']);x={**p,P:1};y={**p,P:2}
    b=exact_split(x,C,E.split(x,C));c=exact_split(y,Q,E.split(y,Q));return p,a,x,b,y,c

if __name__=='__main__':
    p,a,x,b,y,c=setup();print(json.dumps(dict(primary=a,euler=b,square=c)),flush=True)
    nested='--nested' in sys.argv
    for e in map(int,(x for x in sys.argv[1:] if x!='--nested')):
        if nested:
            assert e in c['spectrum'];z=test(y,Q,e,(*F,*G1,*G2),(P,));scope=[12,10,P,2,Q,e]
        else:
            assert e in a['spectrum'];z=test(p,P,e,(*F,*G1,*G2));scope=[12,10,P,e]
        print(json.dumps(dict(scope=scope,**z)),flush=True)
