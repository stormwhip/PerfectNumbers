"""Cold h12 primary-four child-square tertiary axis and terminal exterior."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12FourChild as A,Axis,H18Linear
from Scope import O,SIG,T,S,PrimeRegistry
from H18Carrier import scan_carrier

R=2237083787753914741683698682515078093073600067862452677900571


def run(*,details=False):
    assert __debug__
    b=A.registry();r=PrimeRegistry(json.loads((HERE/'H12FourSquarePrime.json').read_bytes()));auth=lambda p:b(p) or r(p)
    old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth
    try:
        assert auth(R) and SIG(A.B,2)==R*prod(A.PART[2])
        h,p=A.A.H,A.A.P;ex=((p,4),(A.B,2));es,tail=Axis.axis(h,R,ex,auth=auth); assert es==[2,4] and tail==12
        out=[]
        for e in es:
            k,u,rows,f,s=A.context(2,auth,((R,e),));a=Axis.exact(h,u,f,banned=s['absent_bases']);assert a['scope']==k
            d=c=None
            if not a['closed']:
                assert e==2 and {'other','exterior_named'}<=set(a['strict_roles'])
                args=k,rows,f,(T,S,p),s;d=H18Linear.examine(*args);c=scan_carrier(*args,details=details)
                assert d['scope']==c['scope']==k and d['targets']==c['targets'] and d['closed_interior'] and c['role']=='exterior_unnamed_linear_euler'
            out.append(dict(scope=k,support=s,two_target=a,linear=d,carrier=c,closed=a['closed'] or c['closed_exterior']))
        return dict(scope=[18,h,p,4,A.B,2],owner=str(R),axis=es,tail=tail,cuts=out,closed=all(c['closed'] for c in out))
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');ap.add_argument('--details',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(details=a.details)))
    if a.check:assert z==json.loads((HERE/'H12FourSquareReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
