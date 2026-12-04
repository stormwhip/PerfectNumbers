"""Exact f12/h18 mandatory two-level spectrum from offline ECPP factors."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H22 import E,O,R,S,seed,registry,exact_split,abundant
from H54Tight import evaluate
from Roles import known

F=(83215177193,20077379973254700450177745645067,67561226583057180995879464133960209712168459381527)
G=(3,31,79,3343,158174371133529901,6910672759262231705793041647,170016937907823465719610468590854349685011964511)
P,Q=F[-1],G[-1]


def setup():
    assert __debug__
    r=registry((Path(__file__).with_name('H18Primes.json'),));O.owner_registry=lambda:r
    assert all(r(p) for p in (*F,*G)) and prod(F)==R.C.sigma(S,18) and prod(G)==R.C.sigma(P,2)
    par=seed(18);a=exact_split(par,P,E.split(par,P));assert 2 in a['spectrum']
    child={**par,P:2};b=exact_split(child,Q,E.split(child,Q));return par,a,child,b


def test(p,q,e,h,ex=()):
    w={**p,q:e}; x,o,d=E.state(w);a,ns=abundant(w,h)
    if a>2:return dict(closed=True,why='abundance')
    es={r:E.split(w,r) for r in ns};no=[r for r,i in es.items() if not i];oe=[r for r,i in es.items() if i and all(k%2 for k in i)]
    if no or len(oe)+sum(e%2 for e in w.values())>1:return dict(closed=True,why='mandatory',empty=no,forced_euler=oe)
    try:return evaluate(p,e,q,h,ex)
    except AssertionError:return dict(closed=False,why='guard')

if __name__=='__main__':
    p,a,c,b=setup();print(json.dumps(dict(primary=a,secondary=b)),flush=True)
    nested='--nested' in sys.argv[1:]
    for e in map(int,(x for x in sys.argv[1:] if x!='--nested')):
        if nested:
            assert e in b['spectrum'];z=test(c,Q,e,(*F,*G),(P,));scope=[12,18,P,2,Q,e]
        else:
            assert e in a['spectrum'];z=test(p,P,e,(*F,*G));scope=[12,18,P,e]
        print(json.dumps(dict(scope=scope,**z)),flush=True)
