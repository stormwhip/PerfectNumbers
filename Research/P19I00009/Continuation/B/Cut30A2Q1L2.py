"""Cold h30 A2/Q1/K2/L2 entire M partition, including full M2 sigma closure."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Deep import A,B,Q,K,L2,M2,F,X,T,S,case,registry,HERE
from Close32W2 import emit

CERTS=('H30A2K2L2Prime.json','H30A2K2L2M2Primes.json')


def verify():
    assert __debug__
    s=[12,30,A,2,Q,1,K,2,L2,2];pairs=((A,2),(Q,1),(K,2),(L2,2));r={**X.setup(),**dict(pairs)}
    base=B.O.owner_registry;old=base();g=registry(tuple(HERE/f for f in CERTS));B.O.owner_registry=lambda:lambda p:g(p) or old(p)
    try:
        c=B.R.C
        assert prod(F[L2][2])==c.sigma(L2,2) and prod(F[M2][2])==c.sigma(M2,2)
        es=B.E.split(r,M2);assert c.valuation(B.E.state(r)[2],M2)==1 and es==[2,4,6,8]
        for e in es:
            z=case((*pairs,(M2,e)),(T,S,M2),certs=CERTS)
            assert z['floor']=={2:2491,4:2599,6:2909,8:3219}[e]
            emit(z,[*s,M2,e])
    finally:B.O.owner_registry=base
    return dict(scope=s,whole_closed=False,owner=M2,spectrum=es,owner_remaining=[],closed=True,l_remaining=[4],prior_required='Part30A2Q1.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
