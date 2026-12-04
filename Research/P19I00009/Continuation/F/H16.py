"""Exact h16 factorization and forced two-level prime height spectrum."""
import sys,json
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H18 import test
from H22 import E,O,R,S,seed,registry,exact_split

F=(2687,17259217,101063506459969,1424481794728630105583549126585295755595857197522049042671)
G=(3,957949,2651989,31004734867,3188304891679706713,2693336257469374652293371125512185900910138528129298310939102405235899841)
P,Q=F[-1],G[-1]


def setup():
    assert __debug__
    reg=registry((Path(__file__).with_name('H16Primes.json'),));O.owner_registry=lambda:reg
    assert all(reg(p) for p in (*F,*G)) and prod(F)==R.C.sigma(S,16) and prod(G)==R.C.sigma(P,2)
    parent=seed(16);s=exact_split(parent,P,E.split(parent,P));assert 2 in s['spectrum']
    rows={**parent,P:2};b=exact_split(rows,Q,E.split(rows,Q));return parent,s,rows,b

if __name__=='__main__':
    p,s,c,b=setup();print(json.dumps(dict(primary=s,secondary=b)),flush=True)
    mode='--nested' in sys.argv
    for e in map(int,(x for x in sys.argv[1:] if x!='--nested')):
        if mode:
            assert e in b['spectrum'];z=test(c,Q,e,(*F,*G),(P,));scope=[12,16,P,2,Q,e]
        else:
            assert e in s['spectrum'];z=test(p,P,e,(*F,*G));scope=[12,16,P,e]
        print(json.dumps(dict(scope=scope,**z)),flush=True)
