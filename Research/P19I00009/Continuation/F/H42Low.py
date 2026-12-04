"""Exact low-height h42 cuts and independently checked named output factors."""
import json,sys
from fractions import Fraction
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42 import E,O,R,FACT,check as setup,evaluate,seed
from Roles import known

P=FACT[1];V=R.C.valuation
BASE={1:(2,367,3922790083),2:(3,7,31,1747,124021,58777774029199)}
EXTRA=(5,11,13,113,271,281,1163,2663,975521,16448959,233818117998682589)


def run(es):
    setup();par=seed(42);sp=E.split(par,P);assert set(es)<=set(sp)
    r=O.owner_registry();assert all(r(p) for fs in BASE.values() for p in fs) and all(r(p) for p in EXTRA)
    assert all(prod(fs)==R.C.sigma(P,e) for e,fs in BASE.items())
    hints=tuple({*FACT,*EXTRA,*(p for fs in BASE.values() for p in fs)})
    for e in es:
        rows={**par,P:e};X,o,D=E.state(rows);names=known(rows,D,hints)
        abslo=Fraction(o,X);rat=[]
        for p in names:
            c=V(D,p);a=c+c%2;ordinary=Fraction(R.C.sigma(p,a),p**a);abslo*=ordinary
            if e%2==0 and p%4==1:
                b=c+(1-c)%4
                odd=Fraction(R.C.sigma(p,b),p**b)
                rat.append(odd/ordinary)
        abslo*=min([Fraction(1),*rat]);base=dict(scope=[12,42,P,e],mandatory_named=list(names))
        if abslo>2:
            z=dict(**base,method='exact_abundance',numerator=abslo.numerator,denominator=abslo.denominator,closed=True)
        else:
            try:z=dict(**base,method='role_bank',**evaluate(par,e,P,hints))
            except AssertionError:
                # This survey does not count any failed guard as a certificate.
                z=dict(**base,method='unresolved_bank_guard',closed=False)
        print(json.dumps(z),flush=True)
        yield e,z

if __name__=='__main__':
    hs=tuple(map(int,sys.argv[1:]));a=dict(run(hs)); print(json.dumps(dict(closed_heights=[e for e in a if a[e]['closed']],remaining=[e for e in a if not a[e]['closed']])),flush=True)
