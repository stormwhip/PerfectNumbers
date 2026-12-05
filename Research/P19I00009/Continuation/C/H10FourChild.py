"""Cold h10 final primary-four compulsory 7464881 high-child cuts."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10Euler as A,Axis,H18Linear
from Scope import SIG,T,S,O,scope,factors
from DoubleSupport import support
from H18Carrier import scan_carrier

B=7464881
PART={1:(3,883,1409),2:(7,),4:(5,1291),6:(29,211),10:(67,881)}
DONE=(24,26,28,30,32,36,40,44,46)
MORE=(13,17,21,25,29,33,34,37,38,41,42,45)
THIN=(8,10,12,14,16,18,20,22)
AXIS=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34,36,37,38,40,41,42,44,45,46]


def context(e,auth):
    h,p=A.H,A.P; ex=((p,4),(B,e)); rows=scope(h)|dict(ex);o=prod(SIG(q,j) for q,j in rows.items())
    f=tuple(sorted(q for q in set(factors(h))|{5,41}|{r for j,ps in PART.items() if (e+1)%(j+1)==0 for r in ps}|set(O.primes(5000)) if q!=2 and q not in rows and o%q==0))
    return [18,h,p,4,B,e],ex,rows,f,support(rows,f,auth)


def run(es=DONE,*,carrier=False,details=False):
    assert __debug__
    auth=A.registry();old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p=A.H,A.P; assert auth(B) and SIG(p,4)%B==0 and all(auth(q) and SIG(B,e)%q==0 for e,ps in PART.items() for q in ps)
        if carrier:
            assert len(es)==1 and es[0] in THIN
            k,_,rows,f,s=context(es[0],auth);return scan_carrier(k,rows,f,(T,S,p),s,details=details)
        a,tail=Axis.axis(h,B,((p,4),),auth=auth);assert a==AXIS and tail==96
        out=[]
        for e in es:
            k,ex,rows,f,s=context(e,auth);z=Axis.exact(h,ex,f,banned=s['absent_bases']);assert z['scope']==k
            w=None;closed=z['closed']
            if not closed:
                assert e%2==0 and {'other','exterior_named'}<=set(z['strict_roles'])
                w=H18Linear.examine(k,rows,f,(T,S,p),s); assert w['scope']==k
                closed=w['closed_interior'] and w['closed_exterior']
            assert closed==(e in DONE or e in MORE)
            out.append(dict(scope=k,support=s,two_target=z,linear=w,closed=closed))
        return dict(scope=[18,h,p,4],owner=B,axis=a,tail=tail,cuts=out,exact_heights_excluded=[b['scope'][-1] for b in out if b['closed']])
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,nargs='*');ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(tuple(a.e) or DONE,carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/'H10FourChildReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
