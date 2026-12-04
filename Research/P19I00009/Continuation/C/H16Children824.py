"""Cold h16 exact child-eight and child24 tertiary axis narrow scopes."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Post as A,Axis,H18Linear as L
from Scope import O,SIG,scope,T,S,prime,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

Q={8:710901571345723,24:5611120940081}
F={8:(3,3,991,2089,2707,6661,38011,710901571345723),24:()}
G={8:{2:(3,7,24065764006753276175369606593),4:(211,281),6:(29,),8:(73,),10:(23,1409)},
   24:{1:(3,7,179,281,2656079),2:(67,2521609,26546083,7020147907),4:(5,854450673211,19982020255091),6:(197,293860933668302687)}}
DOM={8:(list(range(2,23,2)),45),24:([1,2,4,5,6,8,9,10,12,13,14,16,17,18,20],41)}
TERMINAL={8:(2,4,6),24:(2,4)}


def run(v,*,carrier=None,details=False):
    assert __debug__ and v in Q
    reg=PrimeRegistry(json.loads((HERE/'H16Child8Prime.json').read_bytes()));auth=lambda p:prime(p) or reg(p)
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,r=A.A.H,A.A.P,A.A.R;q=Q[v]
        assert auth(p) and SIG(S,h)%p==0 and auth(r) and SIG(p,2)%r==0 and auth(q) and SIG(r,v)%q==0
        assert (not F[v] or SIG(r,v)==prod(F[v])) and all(auth(x) for x in F[v])
        assert all(auth(x) and SIG(q,e)%x==0 for e,ps in G[v].items() for x in ps)
        ex=((p,2),(r,v));k=[18,h,p,2,r,v];_,_,_,base,_=A.context(v,auth)
        es,tail=Axis.axis(h,q,ex,auth=auth);assert (es,tail)==DOM[v]
        out=[]
        for e in es if carrier is None else (carrier,):
            x=ex+((q,e),);rows=scope(h)|dict(x);out0=prod(SIG(j,d) for j,d in rows.items())
            known=set(base)|set(F[v])|set(O.primes(3000))|{z for d,ps in G[v].items() if (e+1)%(d+1)==0 for z in ps}
            f=tuple(sorted(j for j in known if j not in rows and out0%j==0));s=support(rows,f,auth);key=k+[q,e];args=key,rows,f,(T,S,p),s
            if carrier is not None:
                assert carrier in TERMINAL[v];return scan_carrier(*args,details=details)
            z=Axis.exact(h,x,f,banned=s['absent_bases']);assert z['scope']==key
            b=None;closed=z['closed'] or s['abundant']
            if not closed and {'other','exterior_named'}<=set(z.get('strict_roles',())):
                b=L.examine(*args);assert b['scope']==key;closed=b['closed_interior'] and b['closed_exterior']
            out.append(dict(scope=key,support=s,two_target=z,linear=b,closed=closed))
        return dict(scope=k,owner=str(q),axis=es,tail=tail,cuts=out,remaining=[w['scope'][-1] for w in out if not w['closed']])
    finally:Axis.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(Q));ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(a.v,carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/f'H16Child{a.v}Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
