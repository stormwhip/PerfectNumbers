"""h42 L1/Q4 minimal tertiary branch, exact additional mandatory owner."""
import sys,json
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42One import setup,F
from H42Nested import O,registry
from Close64 import exact_split

C=65705632821897758529735619185541
M=4613878324060288248350001278873079921410375972104373491
FAC=(3,7,4003,11131,M)


def check():
    _,_,ds=setup();p=ds[4][0]['rows'];sp=exact_split(p,C,[2,4,6,8,10,12,14]);assert sp['first_unaffordable']==31
    here=Path(__file__).resolve().parent
    r=registry(tuple(here/n for n in ('H42Primes.json','H42FixedPrimes.json','H42OneDeepPrimes.json')));O.owner_registry=lambda:r
    assert all(r(q) for q in FAC) and prod(FAC)==F.R.C.sigma(C,2)
    rows={**p,C:2};sub=exact_split(rows,M,F.E.split(rows,M));return rows,sub

if __name__=='__main__':
    p,s=check();print(json.dumps(s),flush=True)
    for e in map(int,sys.argv[1:]):
        assert e in s['spectrum'];r={**p,M:e};X,o,D=F.E.state(r);ns=F.known(r,D,(*F.HINTS,*FAC))
        t=tuple(q for q in (F.T,F.S,M,F.Q,C) if F.V(o,q)<r[q]);a,b=F.bank.fermat,F.bank.cost;F.bank.fermat,F.bank.cost=F.accepts,F.cost
        try:z=F.screen(r,t,ns,layer='first')
        finally:F.bank.fermat,F.bank.cost=a,b
        print(json.dumps(dict(scope=[12,42,F.P,1,F.Q,4,C,2,M,e],**z)),flush=True)
