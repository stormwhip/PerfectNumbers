"""Exact h14 primary square, fully authenticated secondary compulsory axis."""
from argparse import ArgumentParser
from functools import cache
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1416 import AX
from Axis import exact,axis
from Multi import mixed
from Scope import S,T,SIG,O,PrimeRegistry,prime,scope

H=14
P=AX[H][0]
Q=25213500111931575482722323466069664036697463763734644522779731


def run(priced=(4,6)):
    assert __debug__ and SIG(S,H)%P==0 and prime(P)
    rg=PrimeRegistry(json.loads((HERE/'H14SquarePrimes.json').read_bytes()))
    @cache
    def auth(q):return rg(q) or prime(q)
    assert SIG(P,2)==3*Q and auth(3) and auth(Q)
    import Axis,Multi
    old=Axis.prime,Multi.prime,O.owner_registry
    Axis.prime=Multi.prime=auth
    try:
        hs,tail=axis(H,Q,((P,2),),auth=auth)
        assert hs==[2,4,6] and tail==14 and set(priced)<=set(hs)
        cuts=[]
        for e in hs:
            more=((P,2),(Q,e)); z=exact(H,more)
            assert z['scope']==[18,H,P,2,Q,e]
            if not z['closed'] and e in priced:
                m=mixed(H,scope(H)|dict(more),receivers=(T,S,Q))
                assert m['scope']==z['scope']
                z=dict(scope=z['scope'],two_target=z,three_target=m,closed=m['closed'])
            cuts.append(z)
    finally:
        Axis.prime,Multi.prime,O.owner_registry=old
    left=[z['scope'][-1] for z in cuts if not z['closed']]
    return dict(scope=[18,H,P,2],owner=str(Q),axis=hs,tail=tail,cuts=cuts,remaining=left,closed=not left)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('priced',type=int,nargs='*')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run(tuple(args.priced) or (4,6))))
    if args.check:assert out==json.loads((HERE/'H14SquareReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
