"""h4 exact primary refinement by third fixed receiver; partial cover."""
from argparse import ArgumentParser
from pathlib import Path
from functools import cache
from math import prod
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Axis,Multi,H4Axis as A,H18Linear as L,H4Desc as D
from Scope import O,T,S,SIG,scope,prime,PrimeRegistry,factors
from DoubleSupport import support
from H18Carrier import scan_carrier

E=(2,4,6,8,10,12,16,18,22,24,26,28,30,36,40)


def run(es=E,*,carrier=None,details=False):
    assert __debug__ and set(es)<=set(E)
    h,p=A.H,A.P; auth0=json.loads((HERE/'H4Primes.json').read_bytes())|json.loads((HERE/'H4EightData.json').read_bytes())['ecpp'];reg=PrimeRegistry(auth0)
    @cache
    def auth(q):return prime(q) or reg(q)
    old=Axis.prime,Multi.prime,L.prime,O.owner_registry;Axis.prime=Multi.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        axis,tail=Axis.axis(h,p,auth=auth);fs={int(e):v for e,v in json.loads((HERE/'H4Positive.json').read_bytes()).items()};fs[8]=D.EIGHT
        assert p in factors(h) and auth(p) and prod(fs[8])==SIG(p,8)
        assert all(auth(q) and SIG(p,e)%q==0 for e,qs in fs.items() for q in qs)
        cuts=[]
        for e in (es if carrier is None else (carrier,)):
            assert e in axis and e in E;key=[18,h,p,e];rows=scope(h)|{p:e};o=prod(SIG(q,j) for q,j in rows.items())
            fs0=set(factors(h))|set(O.primes(3000))|{q for j,v in fs.items() if (e+1)%(j+1)==0 for q in v};known=tuple(sorted(q for q in fs0 if q!=2 and q not in rows and o%q==0));s=support(rows,known,auth)
            if carrier is not None:return scan_carrier(key,rows,known,(T,S,p),s,details=details)
            if s['abundant']:cuts.append(dict(scope=key,support=s,closed=True));continue
            w=Multi.mixed(h,rows,known,banned=s['absent_bases'],receivers=(T,S,p));assert w['scope']==key
            z=None;closed=w['closed']
            if not closed and {'other','exterior_named'}<=set(w['strict_roles']):
                z=L.examine(key,rows,known,(T,S,p),s);assert z['scope']==key;closed=z['closed_interior'] and z['closed_exterior']
            cuts.append(dict(scope=key,support=s,triple=w,linear=z,closed=closed))
        return dict(scope=[18,h],owner=p,axis=axis,tail=tail,cuts=cuts,exact_heights_excluded=[z['scope'][-1] for z in cuts if z['closed']])
    finally:Axis.prime,Multi.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',nargs='*',type=int);ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');a=ap.parse_args()
    print(json.dumps(run(tuple(a.e) or E,carrier=a.carrier,details=a.details),indent=2))
