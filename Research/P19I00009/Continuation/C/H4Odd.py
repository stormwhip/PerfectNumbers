"""Cold exact h4 primary Euler heights priced with three fixed receivers."""
from argparse import ArgumentParser
from pathlib import Path
from functools import cache
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H4Axis as A,Axis
from H18Linear import V
from Scope import T,S,O,SIG,PrimeRegistry,prime,scope,factors,B


def run():
    assert __debug__
    rg=PrimeRegistry(json.loads((HERE/'H4Primes.json').read_bytes()))
    @cache
    def auth(q):return prime(q) or rg(q)
    old=O.owner_registry;O.owner_registry=lambda:auth
    try:
        p=A.P;h=A.H;assert p in factors(h) and auth(p)
        es,tail=Axis.axis(h,p,auth=auth);fs={int(e):v for e,v in json.loads((HERE/'H4Positive.json').read_bytes()).items()}
        assert all(auth(q) and SIG(p,e)%q==0 for e,qs in fs.items() for q in qs)
        out=[]
        for e in (1,5,9,13,17,25,33,37):
            assert e in es and e%4==1
            rows=scope(h)|{p:e};known=set(factors(h))|{q for j,qs in fs.items() if (e+1)%(j+1)==0 for q in qs if q!=2}
            a=V.cost(rows,(T,S,p),known,details=True)
            if a is None:out.append(dict(scope=[18,h,p,e],closed=False,reason='unsupported ordinary owner comparator'));continue
            raw,worst,_,_,g=a;assert worst==1 # fixed primary already supplies Euler
            out.append(dict(scope=[18,h,p,e],targets=(T,S,p),gaps=g,raw_floor=len(str(int(raw)))-1,closed=raw>B))
        return dict(scope=[18,h],owner=p,axis=es,tail=tail,cuts=out,exact_heights_excluded=[z['scope'][-1] for z in out if z['closed']])
    finally:O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H4OddReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
