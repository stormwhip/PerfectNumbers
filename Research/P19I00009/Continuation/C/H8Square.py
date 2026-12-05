"""Exact compulsory secondary axis underneath h8 primary height two."""
from argparse import ArgumentParser
from fractions import Fraction as F
from functools import cache
from math import prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H8 import H,P8,FULL
import Axis,Multi
from Scope import O,PrimeRegistry,S,T,SIG,VP,factors,prime,scope

Q=FULL[2][-1]
DOMAIN=[1,2,4,5,6,8,9,10,12]
LINEAR=(53,131830172093266961,1853028657746737)
PART={1:LINEAR,2:(3,7),4:(5,11,101,5081),
      5:(3,7,53,67,181,6578863),6:(29,127)}


def euler_bans(auth):
    assert auth(Q)
    rows=scope(H)|{P8:2,Q:1}
    owners=(set(factors(H))|set(FULL[2])|set(LINEAR))-rows.keys()
    assert SIG(P8,2)==prod(FULL[2]) and SIG(Q,1)==2*prod(LINEAR)
    assert 3 in owners and all(auth(p) for p in owners)
    A=lambda p,e:F(SIG(p,e),p**e)
    lower=prod(A(p,e) for p,e in rows.items())*prod(A(p,4 if p==3 else 2) for p in owners)
    assert VP(SIG(S,H)*SIG(P8,2),3)==3  # ordinary: exponent >=4
    banned=(5,7)
    assert all(auth(p) and p not in owners|rows.keys() and lower*A(p,2)>2 for p in banned)
    return banned


def run(only=()):
    assert __debug__ and prime(P8) and SIG(S,H)%P8==0
    registry=PrimeRegistry(json.loads((HERE/'H8Primes.json').read_bytes()))
    @cache
    def auth(q):return registry(q) or prime(q)
    assert SIG(P8,2)==prod(FULL[2]) and all(auth(q) for q in FULL[2])
    assert VP(SIG(S,H)*SIG(P8,2),3)==3 and set(only)<=set(DOMAIN)
    assert 2*prod(LINEAR)==SIG(Q,1) and all(auth(q) for q in LINEAR)
    old=Axis.prime,Multi.prime,O.owner_registry
    Axis.prime=Multi.prime=auth
    try:
        prefix=((P8,2),)
        hs,tail=Axis.axis(H,Q,prefix,auth=auth)
        assert hs==DOMAIN and tail==26
        out=[]
        for e in only or hs:
            f=PART.get(e,())
            assert all(auth(q) and SIG(Q,e)%q==0 for q in f)
            a=Axis.exact(H,prefix+((Q,e),),FULL[2]+f,banned=euler_bans(auth) if e==1 else ())
            assert a['scope']==[18,H,P8,2,Q,e]
            if not a['closed'] and e in (6,10,12):
                m=Multi.mixed(H,scope(H)|{P8:2,Q:e},FULL[2]+f,receivers=(T,S,Q))
                assert m['scope']==a['scope']
                a=dict(scope=a['scope'],two_target=a,three_target=m,closed=m['closed'])
            out.append(a)
    finally:
        Axis.prime,Multi.prime,O.owner_registry=old
    left=[e for e in hs if not any(a['scope'][-1]==e and a['closed'] for a in out)]
    return dict(scope=[18,H,P8,2],owner=str(Q),axis=hs,tail=tail,cuts=out,
                remaining=left,closed=not left)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('only',type=int,nargs='*')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run(tuple(args.only))))
    if args.check:assert out==json.loads((HERE/'H8SquareReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
