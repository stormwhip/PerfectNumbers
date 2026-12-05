"""Authenticate complete sigma outputs of h20's forced owner heights 4 and 6."""
from argparse import ArgumentParser
from functools import cache
from math import prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Axis import axis,exact
from Multi import mixed
from Scope import S,T,SIG,O,PrimeRegistry,prime,scope

H=20
P=2233708923792387433596542527687
FACTORS={
    2:(3,97,1052413,370363312729,43989194079397957048983306089232846015751),
    4:(11,11,61,873091,3863061304479713442679167358050448455409620449357863750511394779666276305062644479316626628678874745843526155151),
    6:(7,106163,167143023092872284730074452003804534982692150241796689402362495626379640260674206594948635477218008822197984657335869761578475187212422776243845076383092143764755544090487640757),
}


def run(heights=(4,6)):
    assert __debug__ and set(heights)<=FACTORS.keys() and prime(P) and SIG(S,H)%P==0
    hs,tail=axis(H,P)
    assert hs==[2,4,6,8,10,12] and tail==28
    book={}
    for label in ('High','Square'):
        z=json.loads((HERE/f'H20{label}Primes.json').read_bytes())
        assert not book.keys()&z.keys()
        book.update(z)
    reg=PrimeRegistry(book)
    @cache
    def supported(p):return reg(p) or prime(p)
    # The shared exact functions use the public scoped certifier for each positive owner.
    import Axis,Multi
    old=Axis.prime,Multi.prime,O.owner_registry
    Axis.prime=Multi.prime=supported
    O.owner_registry=lambda:supported
    try:
        out=[]
        for e in heights:
            f=FACTORS[e]
            assert prod(f)==SIG(P,e) and all(supported(p) for p in f)
            z=exact(H,((P,e),),f)
            assert z['scope']==[18,H,P,e]
            if not z['closed']:
                m=mixed(H,scope(H)|{P:e},f)
                assert m['scope']==z['scope']
                z=dict(scope=z['scope'],two_target=z,three_target=m,closed=m['closed'])
            out.append(z)
    finally:
        Axis.prime,Multi.prime,O.owner_registry=old
    return dict(scope=[18,H],owner=str(P),heights=list(heights),cuts=out,exact_heights_excluded=[e for e,z in zip(heights,out) if z['closed']])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('priced',type=int,nargs='*')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run(tuple(args.priced) or (4,6))))
    if args.check:assert out==json.loads((HERE/'H20HighReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
