"""f12/h28 exact mandatory large-owner partition, offline prime verification."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26 import E,O,R,S,seed,registry
from Close64 import exact_split
from H54Tight import evaluate

F=(217275599,1070646767,313444718162610749641,2138574628115499285703867544003293199232363744421740940796762306763613928264328948026108547725917122808337)
P=F[-1]


def setup():
    assert __debug__
    r=registry((Path(__file__).with_name('H28Primes.json'),));O.owner_registry=lambda:r
    assert all(r(p) for p in F) and prod(F)==R.C.sigma(S,28)
    rows=seed(28);s=exact_split(rows,P,E.split(rows,P));return rows,s

if __name__=='__main__':
    p,s=setup();print(json.dumps(s),flush=True)
    for e in map(int,sys.argv[1:]):
        assert e in s['spectrum']
        try:z=evaluate(p,e,P,F)
        except AssertionError:z=dict(closed=False,why='guard')
        print(json.dumps(dict(scope=[12,28,P,e],**z)),flush=True)
