"""Use exact partial abundancy to force v3=2 when h8's named Euler prime is linear."""
from argparse import ArgumentParser
from fractions import Fraction
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Axis import axis,exact
from H8 import FULL,H,P8
from Scope import S,SIG,VP,O,factors,prime,scope


def run():
    assert __debug__ and H==8 and 1 in axis(H,P8)[0]
    rows=scope(H)|{P8:1}
    assert SIG(P8,1)==2*prod(FULL[1]) and all(prime(r) for r in FULL[1])
    assert 7 in FULL[1] and VP(SIG(S,8),3)==2
    compulsory=(set(factors(H))|set(FULL[1]))-rows.keys()-{3}
    # Every other row is ordinary. Distinct positive owners occur to at
    # least their square, even if the actual valuation is larger.
    assert 7 in compulsory and 5 not in compulsory and 5 not in rows
    base=prod(Fraction(SIG(p,e),p**e) for p,e in rows.items())
    lower=base*prod(Fraction(SIG(q,2),q*q) for q in compulsory)
    assert lower*Fraction(SIG(3,4),3**4)>2
    pre=lower*Fraction(SIG(3,2),3**2)
    trial=tuple(p for p in O.primes(1000) if p not in rows.keys()|compulsory|{3})
    absent=tuple(p for p in trial if pre*Fraction(SIG(p,2),p**2)>2)
    assert {5,11,17,23,29,31,41,43}<=set(absent)
    allowed=exact(H,((P8,1),(3,2)),FULL[1],banned=absent)
    assert allowed['scope']==[18,H,P8,1,3,2]
    return dict(scope=[18,H,P8,1],three_exact=2,absent_bases=absent,cut=allowed,closed=allowed['closed'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if args.check:assert out==json.loads((HERE/'H8EulerOneReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
