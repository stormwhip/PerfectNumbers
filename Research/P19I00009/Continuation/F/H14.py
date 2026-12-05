"""Exact h14 primary and largest-primary-square factorization geometry."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H18 import test
from H22 import E,O,R,S,seed,registry,exact_split

F=(3,7,7,829,138739,41,661,10547564603406781,151,220743661,2451318891495866449392418008691)
G=(3,2191363,914037565935679220476531882878554843476259961876451957)
P,Q=F[-1],G[-1]


def setup():
    assert __debug__
    reg=registry((Path(__file__).with_name('H14Primes.json'),));O.owner_registry=lambda:reg
    assert all(reg(p) for p in (*F,*G)) and prod(F)==R.C.sigma(S,14) and prod(G)==R.C.sigma(P,2)
    p=seed(14);a=exact_split(p,P,E.split(p,P));assert 2 in a['spectrum'];r={**p,P:2};b=exact_split(r,Q,E.split(r,Q));return p,a,r,b

if __name__=='__main__':
    p,s,c,b=setup();print(json.dumps(dict(primary=s,secondary=b)),flush=True)
    mode='--nested' in sys.argv
    for e in map(int,(x for x in sys.argv[1:] if x!='--nested')):
        if mode:
            assert e in b['spectrum'];z=test(c,Q,e,(*F,*G),(P,));scope=[12,14,P,2,Q,e]
        else:
            assert e in s['spectrum'];z=test(p,P,e,(*F,*G));scope=[12,14,P,e]
        print(json.dumps(dict(scope=scope,**z)),flush=True)
