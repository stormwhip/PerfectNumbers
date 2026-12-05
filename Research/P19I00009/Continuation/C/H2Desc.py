"""Exact f18/h2 descendant axes under selected mandatory primary exponents."""
from argparse import ArgumentParser
from functools import cache
from math import prod
from pathlib import Path
import sys,json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Axis,Multi,H2Axis as A,H18Linear as L
from Scope import O,SIG,scope,T,S,prime,PrimeRegistry,factors
from DoubleSupport import support
from H18Carrier import scan_carrier

Q={4:201035593577501,6:326426650671183284198793587,16:7017634237206000865852325780917,18:151289999393291340414092241694348639335243115295139133979704549385782372180321405187,84:7017634237206000865852325780917}


def run(v,*,heights=(),carrier=None,details=False,only_axis=False,inspect=None):
    assert __debug__ and v in Q and (carrier is None or not heights)
    h,p,q=A.H,A.P,Q[v];x=((p,v),);k=[18,h,p,v];j=16 if v==84 else v
    a=json.loads((HERE/'H2Data.json').read_bytes());d=json.loads((HERE/'H2DescData.json').read_bytes());reg=PrimeRegistry(a['ecpp']|d['ecpp'])
    @cache
    def auth(t):return prime(t) or reg(t)
    old=Axis.prime,Multi.prime,L.prime,O.owner_registry;Axis.prime=Multi.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        ps={int(e):f for e,f in a['factors'].items()};fs={int(e):t for e,t in d['factors'][str(j)].items()}
        assert p in factors(h) and auth(p) and SIG(S,h)%p==0 and q in ps[j]
        assert prod(ps[j])==SIG(p,j) and SIG(p,v)%q==0
        src={t for e,f in ps.items() if (v+1)%(e+1)==0 for t in f}
        assert all(auth(t) and SIG(p,v)%t==0 for t in src)
        assert all(auth(t) and SIG(q,e)%t==0 for e,ts in fs.items() for t in ts)
        es,tail=Axis.axis(h,q,x,auth=auth);out=[]
        for e in (() if only_axis else (carrier,) if carrier is not None else heights or es):
            assert e in es;key=k+[q,e];rows=scope(h)|dict(x)|{q:e};o=prod(SIG(t,i) for t,i in rows.items())
            known=set(O.primes(3000))|src|set(factors(h))|{t for j,ts in fs.items() if (e+1)%(j+1)==0 for t in ts}
            known=tuple(sorted(t for t in known if t not in rows and t!=2 and o%t==0));s=support(rows,known,auth);args=key,rows,known,(T,S,p),s
            if carrier is not None:return scan_carrier(*args,details=details)
            if inspect is not None:
                assert len(heights)==1
                return inspect(*args)
            z=Axis.exact(h,x+((q,e),),known,banned=s['absent_bases']);assert z['scope']==key
            closed=z['closed'] or s['abundant'];lin=None
            if not closed and e%2==0 and {'other','exterior_named'}<=set(z.get('strict_roles',())):
                lin=L.examine(*args);assert lin['scope']==key;closed=lin['closed_interior'] and lin['closed_exterior']
            out.append(dict(scope=key,support=s,two_target=z,linear=lin,closed=closed))
        done=sorted(t['scope'][-1] for t in out if t['closed']);rem=sorted(set(es)-set(done));return dict(scope=k,owner=q,axis=es,tail=tail,cuts=out,exact_heights_excluded=done,remaining=rem,closed=not rem)
    finally:Axis.prime,Multi.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(Q));ap.add_argument('e',nargs='*',type=int);ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');ap.add_argument('--only-axis',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    r=json.loads(json.dumps(run(a.v,heights=tuple(a.e),carrier=a.carrier,details=a.details,only_axis=a.only_axis)))
    if a.check:assert not a.e and a.carrier is None and not a.only_axis and r==json.loads((HERE/f'H2Desc{a.v}Receipt.json').read_bytes())
    print(json.dumps(r,indent=2))
