"""Exact h16 primary Euler-height-one factor and strict ordinary price proof."""
from argparse import ArgumentParser
from functools import cache
from math import prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1416 import AX
from Axis import axis,exact
from Scope import S,SIG,O,PrimeRegistry,prime

H=16
P,HS,TAIL=AX[H]
FACT=(3,61,149,599,19087805945046889,1441834141515655630361)


def run():
    assert __debug__ and SIG(S,H)%P==0 and (HS,TAIL)==axis(H,P) and 1 in HS
    rg=PrimeRegistry(json.loads((HERE/'H16EulerPrimes.json').read_bytes()))
    @cache
    def auth(q):return rg(q) or prime(q)
    assert SIG(P,1)==2*prod(FACT) and all(auth(q) for q in FACT)
    import Axis
    old=Axis.prime,O.owner_registry
    Axis.prime=auth
    O.owner_registry=lambda:auth
    try:
        z=exact(H,((P,1),),FACT)
    finally:
        Axis.prime,O.owner_registry=old
    assert z['scope']==[18,H,P,1]
    return z


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if args.check:assert out==json.loads((HERE/'H16EulerReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
