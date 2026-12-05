"""Exact h26 P10 remaining fixed-Euler leaf, with full B+1 factor proof."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26Nested import check,P,E,R,O,registry
from H54Tight import cost,accepts
from Roles import T,S,known,screen,V
from Close64 import exact_split

A=20873140489417818872521
C=63052889581326214451483033744534415166634352101147322054928233632491597
F=(2,1447,4217,22247,A,C)


def setup():
    p,hs,b,s=check(10);assert s['spectrum']==[1,2,4,5] and s['first_unaffordable']==11
    here=Path(__file__).resolve().parent;r=registry((here/'H26Primes.json',here/'H26EulerPrimes.json'));O.owner_registry=lambda:r
    assert all(r(q) for q in F) and prod(F)==b+1
    rr={**p,b:1};return b,rr,(*hs,*F),exact_split(rr,C,E.split(rr,C))


def price(rr,hints,add=()):
    X,o,D=E.state(rr);ns=known(rr,D,hints);ts=tuple(q for q in (T,S,P,*add) if R.C.valuation(o,q)<rr[q]);old,flt=V.cost,V.fermat;V.cost,V.fermat=cost,accepts
    try:return screen(rr,ts,ns,layer='first')
    finally:V.cost,V.fermat=old,flt

if __name__=='__main__':
    b,r,h,s=setup();print(json.dumps(s),flush=True)
    print(json.dumps(dict(scope=[12,26,P,10,b,1],**price(r,h))),flush=True)
    for e in map(int,sys.argv[1:]):
        assert e in s['spectrum'];print(json.dumps(dict(scope=[12,26,P,10,b,1,C,e],**price({**r,C:e},h,(C,)))),flush=True)
