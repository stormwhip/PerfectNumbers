"""Exact f18/h4 mandatory descendant axes, no parent closure implied."""
from argparse import ArgumentParser
from functools import cache
from math import prod
from pathlib import Path
import sys,json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Axis, H4Axis as A, H18Linear as L
from Scope import O,SIG,scope,T,S,prime,PrimeRegistry,factors
from DoubleSupport import support
from H18Carrier import scan_carrier

Q={2:58957140129301,4:4054913670939009691,6:142878556941147881965049,8:30690279282486243408375904021,10:859550720227165381818980721203947901826499699}
EIGHT=(3,3,19,14887,212466277,58957140129301,Q[8])


def run(v,*,heights=(),carrier=None,details=False,inspect=None):
    assert __debug__ and v in Q and (carrier is None or not heights)
    h,p,q=A.H,A.P,Q[v];x=((p,v),);k=[18,h,p,v]
    d=json.loads((HERE/('H4EightData.json' if v==8 else 'H4DescData.json')).read_bytes());reg=PrimeRegistry(json.loads((HERE/'H4Primes.json').read_bytes())|d['ecpp'])
    @cache
    def auth(j):return prime(j) or reg(j)
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        src=EIGHT if v==8 else tuple(json.loads((HERE/'H4Positive.json').read_bytes())[str(v)])
        fs={int(e):j for e,j in d['factors'][str(v)].items()}
        assert p in factors(h) and auth(p) and SIG(S,h)%p==0
        assert prod(src)==SIG(p,v) and q in src and all(auth(t) for t in src)
        assert all(auth(t) and SIG(q,e)%t==0 for e,ts in fs.items() for t in ts)
        if v==4:assert SIG(q,2)==prod(fs[2]) and SIG(q,4)==prod(fs[4])
        if v==6:assert SIG(q,2)==prod(fs[2])
        es,tail=Axis.axis(h,q,x,auth=auth);out=[]
        for e in ((carrier,) if carrier is not None else heights or es):
            assert e in es; key=k+[q,e]; rows=scope(h)|dict(x)|{q:e};o=prod(SIG(t,i) for t,i in rows.items())
            known=set(O.primes(3000))|set(src)|set(factors(h))|{t for j,ts in fs.items() if (e+1)%(j+1)==0 for t in ts}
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
    finally:Axis.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(Q));ap.add_argument('e',nargs='*',type=int);ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    r=json.loads(json.dumps(run(a.v,heights=tuple(a.e),carrier=a.carrier,details=a.details)))
    if a.check:assert not a.e and a.carrier is None and r==json.loads((HERE/f'H4Desc{a.v}Receipt.json').read_bytes())
    print(json.dumps(r,indent=2))
