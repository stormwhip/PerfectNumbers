"""Cold exact h12 primary-six compulsory child axis and typed residual."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A,Axis,H18Linear
from Scope import O,scope,SIG,factors,T,S
from DoubleSupport import support
from H18Carrier import scan_carrier

B=879387309011
PART={2:(13,1447,18451,35251603,63204751),4:(5,),6:(7,71,281,31515079,104795321),10:(23,89,199,376083313)}


def context(e,auth,extra=()):
    h,p=A.H,A.P;u=((p,6),(B,e))+tuple(extra);rows=scope(h)|dict(u);o=prod(SIG(q,j) for q,j in rows.items())
    f=tuple(sorted(q for q in set(factors(h))|{886117,999721661}|{r for d,ps in PART.items() if (e+1)%(d+1)==0 for r in ps}|set(O.primes(5000)) if q!=2 and q not in rows and o%q==0))
    return [18,h,*[r for z in u for r in z]],u,rows,f,support(rows,f,auth)


def run(*,carrier=None,details=False):
    assert __debug__
    auth=A.registry();old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p=A.H,A.P
        assert auth(B) and SIG(p,6)%B==0 and all(auth(r) and SIG(p,6)%r==0 for r in (886117,999721661))
        assert all(auth(b) and SIG(B,e)%b==0 for e,ps in PART.items() for b in ps)
        if carrier is not None:
            assert carrier in (2,4,6,8,10,12)
            k,_,rows,f,s=context(carrier,auth)
            return scan_carrier(k,rows,f,(T,S,p),s,details=details)
        es,tail=Axis.axis(h,B,((p,6),),auth=auth);assert es==list(range(2,29,2)) and tail==59
        out=[]
        for e in es:
            key,u,rows,f,s=context(e,auth);z=Axis.exact(h,u,f,banned=s['absent_bases']);assert z['scope']==key
            w=None;closed=z['closed']
            if not closed:
                assert {'other','exterior_named'}<=set(z['strict_roles'])
                w=H18Linear.examine(key,rows,f,(T,S,p),s);assert w['scope']==key
                closed=w['closed_interior'] and w['closed_exterior']
            out.append(dict(scope=key,support=s,two_target=z,linear=w,closed=closed))
        left=[a['scope'][-1] for a in out if not a['closed']]; assert left==[2,4,6,8,10,12]
        return dict(scope=[18,h,p,6],owner=str(B),axis=es,tail=tail,cuts=out,remaining=left)
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/'H12SixChildReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
