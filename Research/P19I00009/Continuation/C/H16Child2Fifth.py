"""Exact h16 R²/38011²/1321² or 1321^6 fifth mandatory owner axis."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Child2Fourth as A,H16Post as P,Axis,H18Linear as L
from Scope import T,S,O,scope,prime,SIG,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

Q={2:15733,6:11146935594313,8:5769753717893923}
F={2:{1:(2,7867),2:(3,7,13,906751),4:(11,11,31,15541,1051108991),6:(449,33779290226636726245307),
      10:(1013,917346875725787822919614803994796059851),12:(6449,25375415646324039219431,1405596202864044394450339)},
   6:{1:(2,13,428728292089),2:(3,2276484237403,18193869754987),4:(13241,19503994938031,59782986429232447441615825726657171),
      6:(7,35281,18084363269046686308831,429527330066159593757001624067213596749673019881559)},
   8:{2:(3,7,139,900794555137,12660612129664651)}}


def run(v,*,carrier=None,interior=None,details=False,subset=(),high=False):
    assert __debug__ and v in Q and (carrier is None or interior is None) and (not high or v==2)
    data=json.loads((HERE/'H16Child2FifthPrimes.json').read_bytes());extra={}
    full={}
    if high:
        d=json.loads((HERE/'H16Child2Fifth2High.json').read_bytes());data.update(d['ecpp']);extra={int(e):fs for e,fs in d['factors'].items()}
        d=json.loads((HERE/'H16Child2Fifth2LowPrimes.json').read_bytes());data.update(d)
        full={8:(3,3,7,13,163,906751,31014186694018273050463),16:(137,12037,2886973049,2960265953170360797811328328683424220721776471708541),18:(19,229,315097,4630703622127397183033081,549483980187658740664687743935515691022929)}
    reg=PrimeRegistry(data);auth=lambda q:prime(q) or reg(q)
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,r=P.A.H,P.A.P,P.A.R;t=A.A.Q;u=A.Q[2];q=Q[v];x=((p,2),(r,2),(t,2),(u,v));k=[18,h,p,2,r,2,t,2,u,v]
        assert auth(p) and SIG(S,h)%p==0 and auth(r) and SIG(p,2)%r==0 and auth(t) and SIG(r,2)%t==0
        chain=((t,2,A.A.F[2],u),(u,v,A.F[2][v],q))
        assert all(SIG(j,e)==prod(fs) and w in fs and all(auth(m) for m in fs) for j,e,fs,w in chain)
        assert all(SIG(q,e)==prod(fs) and all(auth(j) for j in fs) for e,fs in (*F[v].items(),*full.items()))
        assert all(auth(j) and SIG(q,e)%j==0 for e,fs in extra.items() for j in fs)
        _,_,_,base,_=P.context(2,auth);es,tail=Axis.axis(h,q,x,auth=auth);out=[];z0=carrier if carrier is not None else interior
        for e in ((z0,) if z0 is not None else subset or es):
            assert e in es
            rows=scope(h)|dict(x)|{q:e};o=prod(SIG(j,d) for j,d in rows.items());key=k+[q,e]
            known=set(base)|set(A.A.F[2])|set(A.F[2][v])|set(O.primes(3000))|{j for d,fs in (*F[v].items(),*full.items(),*extra.items()) if (e+1)%(d+1)==0 for j in fs}
            f=tuple(sorted(j for j in known if j not in rows and o%j==0));s=support(rows,f,auth);a=key,rows,f,(T,S,p),s
            if carrier is not None:return scan_carrier(*a,details=details)
            if interior is not None:
                from H16PostTen import interior as boxes
                return dict(scope=key,boxes=boxes(rows,f,s,(T,S,p)))
            w=Axis.exact(h,x+((q,e),),f,banned=s['absent_bases']);assert w['scope']==key
            b=None;closed=w['closed'] or s['abundant']
            if not closed and {'other','exterior_named'}<=set(w.get('strict_roles',())):
                b=L.examine(*a);assert b['scope']==key;closed=b['closed_interior'] and b['closed_exterior']
            out.append(dict(scope=key,support=s,two_target=w,linear=b,closed=closed))
        done={w['scope'][-1] for w in out if w['closed']}
        return dict(scope=k,owner=str(q),axis=es,tail=tail,cuts=out,exact_heights_excluded=sorted(done),remaining=sorted(set(es)-done))
    finally:Axis.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(Q));ap.add_argument('e',nargs='*',type=int);ap.add_argument('--carrier',type=int);ap.add_argument('--interior',type=int);ap.add_argument('--details',action='store_true');ap.add_argument('--high',action='store_true');a=ap.parse_args()
    print(json.dumps(run(a.v,carrier=a.carrier,interior=a.interior,details=a.details,subset=tuple(a.e),high=a.high),indent=2))
