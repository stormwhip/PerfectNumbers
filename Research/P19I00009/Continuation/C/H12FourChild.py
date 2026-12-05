"""Cold h12 exact primary-four major compulsory child residual."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A,Axis,H18Linear
from Scope import O,scope,SIG,factors,T,S,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

B=46274169239147595251941627709268261241
D=52704065192651019649136250238346539
CHAIN=[[D,-396667868331880367,1477038139,0,[38794292361227480966427139004997875,15506402829685186451189576090205419]],
       [35682264256448573699154913,-11933708669045,55025113,0,[19758114197689901198395368,8271966057810198025466517]]]
PART={1:(439,D),2:(3,7,127,907,9871,40087),4:(5,2411),6:(35267,4910643641,1009233396529,1881961320401)}


def registry():
    b=A.registry();d=PrimeRegistry({str(D):CHAIN});auth=lambda q:b(q) or d(q)
    assert all(auth(q) and SIG(B,e)%q==0 for e,ps in PART.items() for q in ps) and 2*prod(PART[1])==SIG(B,1)
    assert B in A.FACT[A.H][4] and SIG(A.P,4)==prod(A.FACT[A.H][4]) and all(auth(q) for q in A.FACT[A.H][4])
    return auth


def context(e,auth,extra=()):
    h,p=A.H,A.P;u=((p,4),(B,e))+tuple(extra);rows=scope(h)|dict(u);o=prod(SIG(q,j) for q,j in rows.items());
    f=tuple(sorted(q for q in set(factors(h))|set(A.FACT[h][4])|{r for j,ps in PART.items() if (e+1)%(j+1)==0 for r in ps}|set(O.primes(5000)) if q!=2 and q not in rows and o%q==0))
    return [18,h,*[v for a in u for v in a]],u,rows,f,support(rows,f,auth)


def run(*,carrier=None,details=False):
    assert __debug__
    auth=registry();old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p=A.H,A.P
        if carrier is not None:
            assert carrier in (2,4)
            k,_,rows,f,s=context(carrier,auth)
            return scan_carrier(k,rows,f,(T,S,p),s,details=details)
        es,tail=Axis.axis(h,B,((p,4),),auth=auth);assert es==[1,2,4,5,6,8,9,10] and tail==22
        out=[]
        for e in es:
            key,u,rows,f,s=context(e,auth);z=Axis.exact(h,u,f,banned=s['absent_bases']);assert z['scope']==key
            w=None; closed=z['closed']
            if not closed:
                assert e in (2,4,6) and {'other','exterior_named'}<=set(z['strict_roles'])
                w=H18Linear.examine(key,rows,f,(T,S,p),s);assert w['scope']==key
                closed=w['closed_interior'] and w['closed_exterior']
            out.append(dict(scope=key,support=s,two_target=z,linear=w,closed=closed))
        left=[c['scope'][-1] for c in out if not c['closed']]; assert left==[2,4]
        return dict(scope=[18,h,p,4],owner=str(B),axis=es,tail=tail,cuts=out,remaining=left)
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/'H12FourChildReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
