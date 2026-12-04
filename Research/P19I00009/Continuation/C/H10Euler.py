"""Exact h10 fixed primary Euler compulsory ordinary child axis."""
from argparse import ArgumentParser
from functools import cache
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1012Small import P,FACT
from Scope import PrimeRegistry,prime,S,SIG,O,scope,factors
from DoubleSupport import support
from Axis import axis,exact
import Axis

H=10
P=P[H]
Q=43785632777336248345249
PART={2:(3,3913940689),4:(1291,279671560934671),6:(281,617,16843),10:(23,89)}


def registry():
    r=PrimeRegistry(json.loads((HERE/'H1012Primes.json').read_bytes()))
    @cache
    def auth(p):return prime(p) or r(p)
    assert auth(P) and SIG(S,H)%P==0 and P%4==1
    assert Q in FACT[H][1] and 2*prod(FACT[H][1])==SIG(P,1) and all(auth(p) for p in FACT[H][1])
    assert all(auth(p) and SIG(Q,e)%p==0 for e,rs in PART.items() for p in rs)
    return auth


def run():
    assert __debug__
    auth=registry();old=Axis.prime,O.owner_registry;Axis.prime=auth
    try:
        es,tail=axis(H,Q,((P,1),),auth=auth)
        assert es==list(range(2,19,2)) and tail==39
        f=set(FACT[H][1])|set(factors(H))|set(O.primes(3000));f-={2}; z=[]
        for e in es:
            ex=((P,1),(Q,e)); rows=scope(H)|dict(ex); out=prod(SIG(p,r) for p,r in rows.items())
            hints=tuple(sorted(p for p in f|{a for b,t in PART.items() if (e+1)%(b+1)==0 for a in t} if p not in rows and out%p==0))
            s=support(rows,hints,auth); w=exact(H,ex,hints,banned=s['absent_bases']);assert w['scope']==[18,H,P,1,Q,e]
            z.append(dict(scope=w['scope'],support=s,cut=w))
        remaining=[w['scope'][-1] for w in z if not w['cut']['closed']];assert remaining==[2,4]
        return dict(scope=[18,H,P,1],owner=str(Q),axis=es,tail=tail,cuts=z,remaining=remaining)
    finally:Axis.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10EulerReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
