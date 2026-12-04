"""Exact daughter axis for the fully authenticated remaining h20 primary square."""
from argparse import ArgumentParser
from functools import cache
from math import prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H20High import H,P,FACTORS
from Axis import exact,axis
from Multi import mixed
from Scope import S,T,SIG,O,PrimeRegistry,prime,scope

Q=FACTORS[2][-1]
HINTS={4:(4861,10831),6:(7561,55889),8:(3259,)}


def run(priced=()):
    assert __debug__ and prime(P) and SIG(S,H)%P==0
    rg=PrimeRegistry(json.loads((HERE/'H20SquarePrimes.json').read_bytes()))
    @cache
    def auth(q):return rg(q) or prime(q)
    vals=FACTORS[2]
    assert prod(vals)==SIG(P,2) and all(auth(q) for q in vals)
    import Axis,Multi
    old=Axis.prime,Multi.prime,O.owner_registry
    Axis.prime=Multi.prime=auth
    try:
        hs,tail=axis(H,Q,((P,2),),auth=auth)
        assert hs==[2,4,6,8] and tail==19 and set(priced)<=set(hs)
        cuts=[]; left=[]
        for e in hs:
            ex=((P,2),(Q,e)); rows=scope(H)|dict(ex)
            extra=HINTS.get(e,())
            assert all(auth(q) and SIG(Q,e)%q==0 for q in extra)
            z=exact(H,ex,vals+extra)
            assert z['scope']==[18,H,P,2,Q,e]
            if not z['closed'] and e in priced:
                m=mixed(H,rows,vals+extra,receivers=(T,S,Q))
                assert m['scope']==z['scope']
                z=dict(scope=z['scope'],two_target=z,three_target=m,closed=m['closed'])
            if not z['closed']:left.append(e)
            cuts.append(z)
    finally:
        Axis.prime,Multi.prime,O.owner_registry=old
    return dict(scope=[18,H,P,2],owner=str(Q),axis=hs,tail=tail,cuts=cuts,remaining=left,closed=not left)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('priced',type=int,nargs='*')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run(tuple(args.priced))))
    if args.check:assert out==json.loads((HERE/'H20SquareReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
