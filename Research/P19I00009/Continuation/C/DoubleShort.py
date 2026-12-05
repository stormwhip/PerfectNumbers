"""Exact low 11/3 children with inherited and direct abundance exclusions."""
from argparse import ArgumentParser
from functools import cache
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from DoubleSupport import CASES,Multi,O,S,T,SIG,VP,PrimeRegistry,prod,factors,prime,scope,support
import Axis

CASES_CHILD={14:(11,6,(43,45319)),20:(3,4,(11,11))}


def run(hs,prices):
    assert __debug__ and set(hs)<=CASES_CHILD.keys()
    rg=[PrimeRegistry(json.loads((HERE/f'H{h}SquarePrimes.json').read_bytes())) for h in CASES]
    @cache
    def auth(p):return any(z(p) for z in rg) or prime(p)
    old=Axis.prime,Multi.prime,O.owner_registry
    Axis.prime=Multi.prime=auth; O.owner_registry=lambda:auth
    try:
        fibers=[]
        for h in hs:
            p,q,peel,extra=CASES[h]
            r,e,child=CASES_CHILD[h]
            ex=((p,2),(q,2),(r,e)); prefix=scope(h)|dict(ex[:2]); rows=scope(h)|dict(ex)
            assert auth(p) and SIG(S,h)%p==0 and SIG(p,2)==prod(peel) and q in peel
            assert all(auth(k) and SIG(q,2)%k==0 for k in extra) and SIG(r,e)==prod(child)
            pre=prod(SIG(x,a) for x,a in prefix.items()); assert VP(pre,r)>0
            fixed=pre*SIG(r,e)
            known=set(factors(h))|set(peel)|set(extra)|set(child)|set(O.primes(3000))
            z=support(rows,tuple(k for k in known if fixed%k==0),auth)
            expected=[18,h,p,2,q,2,r,e]; f=peel+extra+child
            two=Axis.exact(h,ex,f,banned=z['absent_bases'])
            assert two['scope']==expected
            out=dict(scope=expected,support=z,two_target=two,closed=two['closed'])
            if h in prices and not out['closed']:
                t=Multi.mixed(h,rows,f,receivers=(T,S,q),banned=z['absent_bases'])
                assert t['scope']==expected
                out.update(three_target=t,closed=t['closed'])
            fibers.append(out)
        return dict(fibers=fibers)
    finally:
        Axis.prime,Multi.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('heights',type=int,nargs='*')
    ap.add_argument('--price',type=int,nargs='*',default=list(CASES_CHILD))
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args()
    hs=a.heights or tuple(CASES)
    out=json.loads(json.dumps(run(hs,a.price)))
    if a.check:
        assert set(hs)<=set(a.price)
        prev=json.loads((HERE/'DoubleShortReceipt.json').read_bytes())
        assert out['fibers']==[z for z in prev['fibers'] if z['scope'][1] in hs]
    print(json.dumps(out,indent=2))
