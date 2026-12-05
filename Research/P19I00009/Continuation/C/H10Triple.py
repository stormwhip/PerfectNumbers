"""Cold h10 exact primary and daughter squares complete third-axis proof."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10Square as A,H10Euler,Axis,H18Linear
from Scope import O,SIG,T,S,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

D=A.D
R=266113729703210470568124733
CHAIN=[[R,-10469585792843,712332513529,0,[138907052223437660597843392,102916166893412794328466021]]]
SQ=(3,10993,31627,5366743,5444161,39212191,1173194480278441,R)
PART={2:SQ,4:(101,3153634704433711),6:(8586641099,2039868049381),8:SQ}


def registry():
    base=A.registry(); rr=PrimeRegistry({str(R):CHAIN});auth=lambda p:base(p) or rr(p)
    assert SIG(D,2)==prod(SQ) and all(auth(p) for p in SQ)
    assert all(auth(p) and SIG(D,e)%p==0 for e,ps in PART.items() for p in ps)
    return auth


def context(e,auth):
    key,ex,rows,f,_=A.context(2,auth,((D,e),));o=prod(SIG(r,b) for r,b in rows.items())
    f=tuple(sorted({r for r in (*f,*PART.get(e,())) if r not in rows and o%r==0}));return key,ex,rows,f,support(rows,f,auth)


def run(*,details=False):
    assert __debug__
    auth=registry();p,h=H10Euler.P,H10Euler.H;pre=((p,2),(A.Q,2));old=Axis.prime,H18Linear.prime,O.owner_registry
    Axis.prime=H18Linear.prime=auth
    try:
        es,tail=Axis.axis(h,D,pre,auth=auth);assert es==[2,4,6,8,10] and tail==21
        aa=[]
        for e in es:
            key,ex,rows,f,s=context(e,auth);z=Axis.exact(h,ex,f,banned=s['absent_bases']);assert z['scope']==key
            w=b=None;closed=z['closed']
            if not closed:
                assert {'other','exterior_named'}<=set(z['strict_roles'])
                k=(key,rows,f,(T,S,D),s);w=H18Linear.examine(*k);assert w['scope']==key and w['closed_interior']
                if not w['closed_exterior']:
                    assert e==2
                    b=scan_carrier(*k,details=details);assert b['scope']==key and b['role']=='exterior_unnamed_linear_euler' and b['targets']==w['targets']
                closed=w['closed_exterior'] or b['closed_exterior']
            aa.append(dict(scope=key,support=s,two_target=z,linear=w,carrier=b,closed=closed))
        return dict(scope=[18,h,p,2,A.Q,2],owner=str(D),axis=es,tail=tail,cuts=aa,closed=all(w['closed'] for w in aa))
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');ap.add_argument('--details',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(details=a.details)))
    if a.check:assert z==json.loads((HERE/'H10TripleReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
