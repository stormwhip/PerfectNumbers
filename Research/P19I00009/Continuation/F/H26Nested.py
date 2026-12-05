"""h26 low P6 and P10 exact nested owner scopes."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26Abundance import setup,evaluate as abound
from H26 import P,E,R,O,seed,registry
from Close64 import exact_split
from H54Tight import evaluate

F={6:(127,18974257,185181981979,871207608053770672186963075373932247187645768110911),
   10:(23,5171,4872809107,357327444123283055312762163240945366199150593274813763072145914469493423451406517365616631191234377945721)}


def check(e):
    a,h=setup();r=registry((Path(__file__).with_name('H26Primes.json'),));O.owner_registry=lambda:r
    assert all(all(r(p) for p in f) and prod(f)==R.C.sigma(P,j) for j,f in F.items())
    assert e in a['primary']['spectrum'];rows={**seed(26),P:e};q=F[e][-1]
    s=exact_split(rows,q,E.split(rows,q));return rows,(*h,*F[e]),q,s

if __name__=='__main__':
    e,*hs=map(int,sys.argv[1:]);rows,hints,q,s=check(e);print(json.dumps(s),flush=True)
    for x in hs:
        assert x in s['spectrum'];ad,ns=abound({**rows,q:x},hints)
        if ad>2:z=dict(why='abundance',closed=True)
        else:
            try:z=evaluate(rows,x,q,hints,(P,))
            except AssertionError:z=dict(why='unresolved_guard',closed=False)
        print(json.dumps(dict(scope=[12,26,P,e,q,x],**z)),flush=True)
