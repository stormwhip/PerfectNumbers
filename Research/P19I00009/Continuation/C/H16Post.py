"""Cold h16 high exact child cuts and narrower 28/32/36/10 typed roles."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16LargeChild as A,Axis,H18Linear as L
from Scope import O,SIG,prime,PrimeRegistry,scope,T,S,factors
from DoubleSupport import support
from H18Carrier import scan_carrier

F={2:(3,2707,38011),4:(16981,5611120940081),6:(29,71,197,1093,879859,75396495791),
   10:(67,1783,23456812833968281279160949656647971791),12:(1249,12473761,55517432998448594397607675961880306609229),
   28:(59,1103,192271,1838428624327),36:(164429,2640951221)}
DONE=(38,48,50,54,64)
NARROW=(10,28,32,36)


def context(e,auth):
    h,p,r=A.H,A.P,A.R; ex=((p,2),(r,e)); rows=scope(h)|dict(ex);o=prod(SIG(q,j) for q,j in rows.items())
    known=set(factors(h))|{103,443,46328231,57608503197161083}|set(O.primes(3000))
    f=tuple(sorted({q for q in known if q not in rows and o%q==0}|{q for d,ps in F.items() if (e+1)%(d+1)==0 for q in ps}))
    assert all(q not in rows and auth(q) and o%q==0 for q in f)
    return [18,h,p,2,r,e],ex,rows,f,support(rows,f,auth)


def run(es=DONE,*,carrier=False,details=False):
    assert __debug__
    q={}
    for name in ('H16LargePrimes.json','H16PostPrimes.json'):q.update(json.loads((HERE/name).read_bytes()))
    reg=PrimeRegistry(q);auth=lambda p:prime(p) or reg(p)
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,r=A.H,A.P,A.R;assert auth(p) and SIG(S,h)%p==0 and auth(r) and SIG(p,2)%r==0
        assert all(auth(q) and SIG(r,e)%q==0 for e,f in F.items() for q in f)
        out=[]
        for e in es:
            k,ex,rows,f,s=context(e,auth);a=k,rows,f,(T,S,p),s
            if carrier:
                assert len(es)==1 and e in NARROW
                return scan_carrier(*a,details=details)
            z=Axis.exact(h,ex,f,banned=s['absent_bases']);assert z['scope']==k
            b=None;closed=z['closed']
            if not closed:
                assert {'other','exterior_named'}<=set(z['strict_roles']);b=L.examine(*a);assert b['scope']==k
                closed=b['closed_interior'] and b['closed_exterior']
            assert closed==(e in DONE)
            out.append(dict(scope=k,support=s,two_target=z,linear=b,closed=closed))
        return dict(scope=[18,h,p,2],cuts=out,exact_heights_excluded=[x['scope'][-1] for x in out if x['closed']])
    finally:Axis.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,nargs='*');ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(tuple(a.e) or DONE,carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/'H16PostReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
