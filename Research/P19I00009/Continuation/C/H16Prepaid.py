"""Scoped h16 primary-square prepaid price and anonymous carrier roles."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H16SquareRoles import P,R,H
from H18Linear import examine
from H18Carrier import scan_carrier
from DoubleSupport import support
from Scope import init,scope,prime,T,S,SIG,O,factors,prod


def context(height=None):
    assert __debug__ and prime(P) and SIG(S,H)%P==0 and prime(R) and SIG(P,2)%R==0
    init(); rows=scope(H)|{P:2}; key=[18,H,P,2]
    known=set(factors(H))|{R}|set(O.primes(3000))
    if height is not None:
        from H16ChildSupport import FACT
        rows[R]=height; key.extend((R,height)); known.update(FACT.get(height,()))
    known.difference_update(rows)
    ox=prod(SIG(p,e) for p,e in rows.items())
    supp=support(rows,tuple(p for p in known if ox%p==0),prime)
    return key,rows,known,(T,S,P),supp


def run(*,carrier=False,details=False,height=None):
    a=context(height)
    if carrier:return scan_carrier(*a,details=details)
    return examine(*a)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');z=ap.parse_args()
    out=json.loads(json.dumps(run(carrier=z.carrier,details=z.details)))
    if z.check:assert out==json.loads((HERE/f'H16Prepaid{"Carrier" if z.carrier else ""}Receipt.json').read_bytes())
    print(json.dumps(out,indent=2))
