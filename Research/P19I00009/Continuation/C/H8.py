"""Exact h8 compulsory axis with fixed-3 deductions and explicit sigma factors."""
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
from Scope import S,SIG,VP,P8,O,PrimeRegistry,prime,scope

H=8
AXIS=[1,2,4,5,6,8,9,10,12,13,14,16,17,18]
FULL={1:(7,19,176333,1117403378168727779),
      2:(3,2450863,14428039267,25894219205517829206487394371563241),
      4:(5,11,137194961576648854320435024876950409148478923920105737653942455428896016849693798303419768290309771611)}
PART={5:(31,43,547,22129,14329009,176333,491581,2450863,14428039267),
      6:(29,71,631,5471053183),8:(37,109,59077,11288287,2450863,14428039267)}


def run(priced=(), wanted=()):
    assert __debug__ and SIG(S,H)%P8==0 and VP(SIG(S,H),3)==2 and prime(P8)
    rg=PrimeRegistry(json.loads((HERE/'H8Primes.json').read_bytes()))
    @cache
    def auth(q):return rg(q) or prime(q)
    import Axis,Multi
    old=Axis.prime,Multi.prime,O.owner_registry
    Axis.prime=Multi.prime=auth
    try:
        hs,tail=axis(H,P8,auth=auth)
        assert hs==AXIS and tail==37 and set(priced)|set(wanted)<=set(hs)
        out=[]
        for e in wanted or hs:
            f=FULL.get(e,())
            if f:assert SIG(P8,e)==prod(f)*(1+e%2) and all(auth(q) for q in f)
            part=PART.get(e,())
            assert all(auth(q) and SIG(P8,e)%q==0 for q in part)
            a=exact(H,((P8,e),),f+part)
            assert a['scope']==[18,H,P8,e]
            if not a['closed'] and e in priced:
                z=mixed(H,scope(H)|{P8:e},f+part)
                assert z['scope']==a['scope']
                a=dict(scope=a['scope'],two_target=a,three_target=z,closed=z['closed'])
            out.append(a)
    finally:
        Axis.prime,Multi.prime,O.owner_registry=old
    cuts=[z['scope'][-1] for z in out if z['closed']]
    return dict(scope=[18,H],owner=str(P8),axis=hs,tail=tail,cuts=out,
                exact_heights_excluded=cuts,remaining=[e for e in hs if e not in cuts])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('wanted',type=int,nargs='*')
    ap.add_argument('--priced',nargs='*',type=int,default=[8,10,12,16])
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run(tuple(args.priced),tuple(args.wanted))))
    if args.check:assert out==json.loads((HERE/'H8Receipt.json').read_bytes())
    print(json.dumps(out,indent=2))
