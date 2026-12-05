"""Standalone exact f12/h44 whole-cell verifier (no aggregate replay)."""
import json,sys
from pathlib import Path
from fractions import Fraction
from hashlib import sha256
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H44
from Roles import known,T,S
from TightBank import cost
from PrimeFilter import accepts
import ManyTargets as bank


def bound():
    parent,_=H44.setup();rows={**parent,H44.L:2,H44.J:2}
    X,out,D=H44.E.state(rows);names=known(rows,D,H44.HINTS)
    old=bank.fermat;bank.fermat=accepts
    try:raw,worst,_,_,gaps=cost(rows,(T,S,H44.L,H44.J),names,details=True)
    finally:bank.fermat=old
    assert gaps==[11,43,1,1] and raw>H44.R.B*worst
    price=len(str(int(raw/worst)))-1;assert price==2528
    assert all(e%2==0 for e in rows.values()) and len(names)==18
    assert all(p not in rows and D%p==0 and H44.O.owner_registry()(p) for p in names)
    # Under any anonymous Euler placement, every named mandatory prime has
    # even exponent at least the smallest even height covering its demand.
    lower=Fraction(out,X)
    for q in names:
        c=H44.V(D,q);e=c+c%2;assert e>=2 and e%2==0
        lower*=Fraction(H44.R.C.sigma(q,e),q**e)
    assert lower>2
    return dict(scope=[12,44,H44.L,2,H44.J,2],named_owners=names,named_euler_price_floor=price,
                numerator=lower.numerator,denominator=lower.denominator,
                strict_integer_gap=lower.numerator-2*lower.denominator,closed=True)


def check():
    assert __debug__
    a=H44.check();assert (a['f'],a['h'],a['remaining'],a['whole_cell'])==(12,44,[[2,2]],False)
    assert a['primary']['owner']==H44.L and a['secondary'][2]['split']['owner']==H44.J
    # Only a strict named/nonlinear rebate comparison is needed to exclude
    # named Euler; the exact abundance bound below handles ALL anonymous
    # Euler roles, including carriers and free. Recompute the exact same
    # bank from the accepted four-receiver carrier state without LLL/CRT.
    z=bound();assert z['closed'] and z['scope']==[12,44,H44.L,2,H44.J,2]
    print(json.dumps(z),flush=True)
    pd=set(a['primary']['spectrum']);assert pd-set(a['primary_closed'])=={2}
    assert set(a['secondary'][2]['split']['spectrum'])-set(a['secondary'][2]['closed'])=={2}
    assert a['secondary'][4]['split']['spectrum']==a['secondary'][4]['closed']
    paths={(i,) for i in a['primary_closed'] if i!=4}|{(4,j) for j in a['secondary'][4]['closed']}|{(2,j) for j in (*a['secondary'][2]['closed'],2)}
    assert len(paths)==14
    return dict(f=12,h=44,closed=True,covered=sorted(paths),remaining=[],
                final=dict(scope=z['scope'],named_euler_price_floor=z['named_euler_price_floor'],anonymous_euler_abundance=True,
                           abundance_sha256=sha256(f"{z['numerator']}/{z['denominator']}".encode('ascii')).hexdigest()))

if __name__=='__main__':
    assert sys.argv[1:] in ([],['--check'])
    print(json.dumps(check()),flush=True)
