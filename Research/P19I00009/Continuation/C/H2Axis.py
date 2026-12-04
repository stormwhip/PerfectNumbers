"""Cold exact f18/h2 mandatory primary axis, with two- and three-target refinements."""
from argparse import ArgumentParser
from pathlib import Path
from functools import cache
from math import prod
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Axis,Multi,H18Linear as L
from Scope import O,SIG,scope,T,S,prime,PrimeRegistry,factors
from DoubleSupport import support
from H18Carrier import scan_carrier

H=2
P=206803


def run(*,heights=(),carrier=None,details=False,triple=False):
    assert __debug__ and (carrier is None or not heights)
    d=json.loads((HERE/'H2Data.json').read_bytes());reg=PrimeRegistry(d['ecpp'])
    @cache
    def auth(q):return prime(q) or reg(q)
    old=Axis.prime,Multi.prime,L.prime,O.owner_registry;Axis.prime=Multi.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        assert P in factors(H) and auth(P) and SIG(S,H)%P==0
        es,tail=Axis.axis(H,P,auth=auth);assert es==list(range(2,91,2)) and tail==183
        fs={int(e):r for e,r in d['factors'].items()}
        assert all(auth(q) and SIG(P,e)%q==0 for e,qs in fs.items() for q in qs)
        assert all(prod(fs[e])==SIG(P,e) for e in (2,4,6,16,18))
        opts=[]
        for e in ((carrier,) if carrier is not None else heights or es):
            assert e in es; k=[18,H,P,e];rows=scope(H)|{P:e};o=prod(SIG(p,i) for p,i in rows.items());q0=set(factors(H))|set(O.primes(3000))
            q0.update(q for j,qs in fs.items() if (e+1)%(j+1)==0 for q in qs)
            known=tuple(sorted(q for q in q0 if q not in rows and q!=2 and o%q==0));s=support(rows,known,auth);args=k,rows,known,(T,S,P),s
            if carrier is not None:return scan_carrier(*args,details=details)
            z=Axis.exact(H,((P,e),),known,banned=s['absent_bases']);assert z['scope']==k
            closed=z['closed'] or s['abundant'];t=lin=None;w=z
            if triple and not closed and not {'other','exterior_named'}<=set(w.get('strict_roles',())):
                t=w=Multi.mixed(H,rows,known,banned=s['absent_bases'],receivers=(T,S,P));assert w['scope']==k;closed=w['closed']
            if not closed and {'other','exterior_named'}<=set(w.get('strict_roles',())):
                lin=L.examine(*args);assert lin['scope']==k;closed=lin['closed_interior'] and lin['closed_exterior']
            opts.append(dict(scope=k,support=s,two_target=z,triple=t,linear=lin,closed=closed))
        done={x['scope'][-1] for x in opts if x['closed']};remaining=sorted(set(es)-done)
        return dict(scope=[18,H],owner=P,axis=es,tail=tail,cuts=opts,exact_heights_excluded=sorted(done),remaining=remaining,closed=not remaining)
    finally:Axis.prime,Multi.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',nargs='*',type=int);ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');ap.add_argument('--triple',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(heights=tuple(a.e),carrier=a.carrier,details=a.details,triple=a.triple)))
    if a.check:
        name='H2TripleReceipt.json' if a.triple else 'H2AxisReceipt.json';assert a.carrier is None and z==json.loads((HERE/name).read_bytes())
    print(json.dumps(z,indent=2))
