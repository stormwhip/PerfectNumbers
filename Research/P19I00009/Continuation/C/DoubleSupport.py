"""Authenticated small support and joint role bounds on exact h14/h20 squares."""
from argparse import ArgumentParser
from functools import cache
from fractions import Fraction
from pathlib import Path
from math import gcd,prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H14Square as h14
import H20Square as h20
import Multi
from Scope import O,S,T,SIG,VP,PrimeRegistry,factors,prime,scope

CASES={14:(h14.P,h14.Q,(3,h14.Q),(937,)),20:(h20.P,h20.Q,h20.FACTORS[2],(73,1531))}


def support(rows,known,auth,*,floor=()):
    assert all(auth(p) for p in rows.keys()|set(known))
    out=prod(SIG(p,e) for p,e in rows.items())
    base={p:VP(out,p) for p in known if p not in rows and out%p==0}
    assert set(dict(floor))<=base.keys()
    norm={p:max(c,dict(floor).get(p,0)) for p,c in base.items()}
    fixed=prod(Fraction(SIG(p,e),p**e) for p,e in rows.items())
    odd=any(e%2 for e in rows.values()); absent=set(); witnesses=[]
    trial=set(O.primes(500))-{2}-rows.keys()-base.keys()
    for _ in range(20):
        ban=prod(absent)
        lo={p:next(e for e in range(c,c+1000) if (e%2==0 or not odd and p%4==e%4==1) and gcd(SIG(p,e),ban)==1) for p,c in norm.items()}
        lb=fixed*prod(Fraction(SIG(p,e),p**e) for p,e in lo.items())
        now=sorted(p for p in trial-absent if lb*Fraction(SIG(p,k:=1 if not odd and p%4==1 else 2),p**k)>2)
        if not now or lb>2:
            return dict(absent_bases=sorted(absent),minima=sorted(lo.items()),steps=witnesses,abundant=lb>2)
        assert all(auth(p) for p in now)
        witnesses.append(now); absent.update(now)
    raise AssertionError('support iteration guard')


def run(hs,prices):
    assert __debug__ and set(hs)<=CASES.keys()
    rg=[PrimeRegistry(json.loads((HERE/f'H{h}SquarePrimes.json').read_bytes())) for h in CASES]
    @cache
    def auth(p):return any(z(p) for z in rg) or prime(p)
    old=Multi.prime,O.owner_registry
    Multi.prime=auth; O.owner_registry=lambda:auth
    fibers=[]
    try:
        for h in hs:
            p,q,peel,extra=CASES[h]; rows=scope(h)|{p:2,q:2}
            assert auth(p) and SIG(S,h)%p==0 and SIG(p,2)==prod(peel) and q in peel
            assert all(auth(r) and SIG(q,2)%r==0 for r in extra)
            known=tuple(set(factors(h))|set(peel)|set(extra)|set(O.primes(3000)))
            out=prod(SIG(a,e) for a,e in rows.items())
            z=support(rows,tuple(r for r in known if out%r==0),auth)
            a=dict(scope=[18,h,p,2,q,2],support=z)
            if h in prices:
                z2=Multi.mixed(h,rows,peel+extra,receivers=(T,S,q),banned=z['absent_bases'])
                assert z2['scope']==a['scope']
                a['cut']=z2
            fibers.append(a)
    finally:
        Multi.prime,O.owner_registry=old
    return dict(fibers=fibers)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('heights',type=int,nargs='*')
    ap.add_argument('--price',type=int,nargs='*',default=list(CASES))
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args()
    hs=a.heights or tuple(CASES)
    out=json.loads(json.dumps(run(hs,a.price)))
    if a.check:
        assert set(hs)<=set(a.price)
        prev=json.loads((HERE/'DoubleSupportReceipt.json').read_bytes())
        assert out['fibers']==[z for z in prev['fibers'] if z['scope'][1] in hs]
    print(json.dumps(out,indent=2))
