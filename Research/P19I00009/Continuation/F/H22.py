"""Exact f12/h22 full primary cyclotomic factorization and role scout."""
import sys,json
from pathlib import Path
from fractions import Fraction
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26 import E,O,R,S,seed,registry
from Close64 import exact_split
from Roles import known
from H54Tight import evaluate

F=(47,588893,21797010163,208634206013142001,2327045795617566162131,110158916652117209868467446200133793907548242713832445239)
P=F[-1]
V=R.C.valuation
I=lambda p,k:Fraction(R.C.sigma(p,k),p**k)


def setup():
    assert __debug__
    r=registry((Path(__file__).with_name('H22Primes.json'),));O.owner_registry=lambda:r
    assert all(r(p) for p in F) and prod(F)==R.C.sigma(S,22)
    rows=seed(22);return rows,exact_split(rows,P,E.split(rows,P))


def abundant(rows,h):
    X,o,d=E.state(rows);ns=known(rows,d,h);a=Fraction(o,X);b=[];odd=any(e%2 for e in rows.values())
    for q in ns:
        c=V(d,q);e=c+c%2;a*=I(q,e)
        if not odd and q%4==1:b.append(I(q,c+(1-c)%4)/I(q,e))
    return a*min([Fraction(1),*b]),ns

if __name__=='__main__':
    p,s=setup();print(json.dumps(s),flush=True)
    for e in map(int,sys.argv[1:]):
        assert e in s['spectrum'];r={**p,P:e};a,n=abundant(r,F)
        hs={q:E.split(r,q) for q in n};no=[q for q,t in hs.items() if not t];odd=[q for q,t in hs.items() if t and all(i%2 for i in t)]
        if no or e%2+len(odd)>1:z=dict(why='mandatory',empty=no,multiple_euler=odd,closed=True)
        elif a>2:z=dict(why='abundance',closed=True)
        else:
            try:z=evaluate(p,e,P,F)
            except AssertionError:z=dict(why='unresolved_guard',closed=False)
        print(json.dumps(dict(scope=[12,22,P,e],**z)),flush=True)
