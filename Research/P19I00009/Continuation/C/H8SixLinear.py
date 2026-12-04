"""Prepaid role restrictions under the exact h8 primary-six 3-adic alternatives."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H18Linear import H8,P8,h8_probe,h8_context
from H18Carrier import scan_carrier


def run(a):
    assert __debug__ and a in (2,6)
    r=h8_probe(a==2,high=a==6)
    assert r['scope']==([18,H8,P8,6,3,2] if a==2 else [18,H8,P8,6])
    return dict(**r,three_exact=a if a==2 else None,three_at_least=a)


def scan(a):
    assert a in (2,6)
    r=scan_carrier(*h8_context(a==2,high=a==6))
    return dict(**r,three_exact=a if a==2 else None,three_at_least=a)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('a',type=int,choices=(2,6));ap.add_argument('--carrier',action='store_true');ap.add_argument('--check',action='store_true');z=ap.parse_args()
    x=json.loads(json.dumps((scan if z.carrier else run)(z.a)))
    if z.check:
        f=HERE/f'H8Six{"Carrier" if z.carrier else "Linear"}Receipt.json'
        assert x==next(y for y in json.loads(f.read_bytes())['fibers'] if y['three_at_least']==z.a)
    print(json.dumps(x,indent=2))
