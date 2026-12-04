"""Local exact h42 scout. Discovery factors are not assumed prime."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'B')]
from Close64 import E,O,R,S,part,registry
from Domain import seed
from Roles import known
from fractions import Fraction
from H54Tight import evaluate

FACT=(16427,2879327920921)

def check():
    assert __debug__
    reg=registry(());O.owner_registry=lambda:reg
    phi=part(S,43);rows=seed(42);X,out,D=E.state(rows)
    assert all(reg(p) and phi%p==0 and D%p==0 for p in FACT)
    names=known(rows,D,FACT);low=Fraction(out,X)
    for p in names:
        v=R.C.valuation(D,p);low*=Fraction(R.C.sigma(p,v+v%2),p**(v+v%2))
    return dict(scope=[12,42],named=names,factor_spectra={p:E.split(rows,p) for p in FACT},
                ordinary_abundance_strict=low>2,closure=False)

if __name__=='__main__':
    print(json.dumps(check()),flush=True)
    rows=seed(42);owner=FACT[1];scope=E.split(rows,owner)
    upper=[20,21,22,24,25,26,28,29,30,32,33,34,36,37,38,40,41]
    if sys.argv[1:]==['--check-upper']:
        from Close64 import exact_split
        sp=exact_split(rows,owner,[1,2,4,5,6,8,9,10,12,13,14,16,17,18,*upper])
        assert [e for e in scope if e>=20]==upper
        for e in upper:
            report=evaluate(rows,e,owner,FACT);assert report['closed']
            print(json.dumps(dict(scope=[12,42,owner,e],**report)),flush=True)
        print(json.dumps(dict(scope=[12,42],primary=sp,closed_heights=upper,remaining=[e for e in scope if e<20],closed=False)),flush=True)
    else:
        for e in map(int,sys.argv[1:]):
            assert e in scope
            print(json.dumps(dict(scope=[12,42,owner,e],**evaluate(rows,e,owner,FACT))),flush=True)
