"""Exact h26 abundance pruning, with possible one named Euler rebate."""
import sys,json
from pathlib import Path
from fractions import Fraction
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26 import check,P,Q,F,E,O,R,V,seed
from Roles import known

I=lambda p,e:Fraction(R.C.sigma(p,e),p**e)

SIG={1:(2,3,5,28476955709),2:(7,646981,4024507,40043070799)}
# Only explicit candidates are added; a cofactor is never assumed to be prime.
EXTRA=(11,181,241,1151,405041871821,8161,25339,16673444803009)


def setup():
    a=check();r=O.owner_registry()
    assert all(r(p) for fs in SIG.values() for p in fs) and all(r(p) for p in EXTRA)
    assert all(prod(fs)==R.C.sigma(P,e) for e,fs in SIG.items())
    # The order-three product for P is imposed only when checked exactly.
    assert all(R.C.sigma(P,4)%p==0 for p in EXTRA[:5])
    assert R.C.sigma(Q,2)==3*prod(EXTRA[5:])
    return a,(*a['named'],*EXTRA,*(p for fs in SIG.values() for p in fs))


def evaluate(rows,hints):
    X,o,D=E.state(rows);ns=known(rows,D,hints);base=Fraction(o,X);rat=[]
    for p in ns:
        c=V(D,p);e=c+c%2;a=I(p,e);base*=a
        if not any(x%2 for x in rows.values()) and p%4==1:rat.append(I(p,c+(1-c)%4)/a)
    return base*min([Fraction(1),*rat]),ns


def run():
    a,h=setup();p=seed(26);cuts=[]
    for e in a['primary']['spectrum']:
        b,ns=evaluate({**p,P:e},h)
        if b>2:cuts.append(e)
    return dict(scope=[12,26],split=a['primary'],abundance_closed=cuts,remaining=[e for e in a['primary']['spectrum'] if e not in cuts],closed=False)

if __name__=='__main__':print(json.dumps(run()),flush=True)
