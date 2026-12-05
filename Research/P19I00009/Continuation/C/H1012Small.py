"""Exact low compulsory-primary heights with complete indexed sigma factor products."""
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
from Scope import SIG,O,PrimeRegistry,prime,scope

P={10:139865333555215418414870895127016861,12:61098401334555443}
DOM={10:([1,2,4,5,6,8,9,10,12,13],27),12:(list(range(2,27,2)),54)}
PRICED={10:(10,12),12:(18,20,22,24)}
PART={10:{5:(44337949,72266419,151,409)}}
FACT={10:{1:(3,53,139,72266419,43785632777336248345249),
          2:(7,37,44337949,952487421528158974411577317,1788486054214056731745509051356189)},
      12:{2:(3733014645638406399319031775481693,),
          4:(41,71,71,151,18691,516262663917252341,46274169239147595251941627709268261241)}}


def run(heights=(10,12),extra=False):
    assert __debug__ and set(heights)<=P.keys()
    reg=PrimeRegistry(json.loads((HERE/'H1012Primes.json').read_bytes()))
    @cache
    def auth(q):return reg(q) or prime(q)
    import Axis,Multi
    old=Axis.prime,Multi.prime,O.owner_registry
    Axis.prime=Multi.prime=auth
    try:
        out=[]
        for h in heights:
            p=P[h]; es,tail=axis(h,p,auth=auth)
            assert (es,tail)==DOM[h]
            cuts=[]
            for e in es:
                f=FACT[h].get(e,())
                if f:assert prod(f)*(1+e%2)==SIG(p,e) and all(auth(q) for q in f)
                part=PART.get(h,{}).get(e,())
                assert all(auth(q) and SIG(p,e)%q==0 for q in part)
                z=exact(h,((p,e),),f+part)
                assert z['scope']==[18,h,p,e]
                if not z['closed'] and (e in PRICED[h] or extra and f):
                    m=mixed(h,scope(h)|{p:e},f)
                    assert m['scope']==z['scope']
                    z=dict(scope=z['scope'],two_target=z,three_target=m,closed=m['closed'])
                cuts.append(z)
            out.append(dict(scope=[18,h],owner=str(p),axis=es,tail=tail,cuts=cuts,
                            exact_heights_excluded=[z['scope'][-1] for z in cuts if z['closed']]))
    finally:
        Axis.prime,Multi.prime,O.owner_registry=old
    return dict(fibers=out)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('heights',type=int,nargs='*')
    ap.add_argument('--extra',action='store_true')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    hs=tuple(args.heights) or (10,12)
    out=json.loads(json.dumps(run(hs,args.extra)))
    if args.check:
        book=json.loads((HERE/'H1012SmallReceipt.json').read_bytes())
        assert out['fibers']==[z for z in book['fibers'] if z['scope'][1] in hs]
    print(json.dumps(out,indent=2))
