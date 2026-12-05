"""Prepaid anonymous Euler restrictions of exact h12 primary heights 10/12."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1012Small import P
from Scope import init,scope,prime,SIG,O,T,S,factors
from H18Linear import examine
from H18Carrier import scan_carrier

PART={10:(11,23,89,727,3499,82193),12:(13,1483)}


def context(e):
    h=12;p=P[h]
    assert __debug__ and e in PART and prime(p) and SIG(S,h)%p==0
    assert all(prime(q) and SIG(p,e)%q==0 for q in PART[e])
    init(); rows=scope(h)|{p:e};known=set(factors(h))|set(PART[e])|set(O.primes(3000))
    return [18,h,p,e],rows,known,(T,S,p),dict(absent_bases=[])


def run(e,*,carrier=False,details=False,cap=2000000):
    a=context(e)
    return scan_carrier(*a,details=details,cap=cap) if carrier else examine(*a)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,choices=(10,12));ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--cap',type=int,default=2000000);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(a.e,carrier=a.carrier,details=a.details,cap=a.cap)))
    if a.check:assert z==next(r for r in json.loads((HERE/f'H12{"Carrier" if a.carrier else "Linear"}Receipt.json').read_bytes())['fibers'] if r['scope'][-1]==a.e)
    print(json.dumps(z,indent=2))
