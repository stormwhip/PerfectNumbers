"""Cold h12 exact primary height eight scoped typed roles and exterior scan."""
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

PART=(54561763027,)


def context(auth):
    h,p=A.H,A.P; ex=((p,8),);rows=scope(h)|dict(ex);o=prod(SIG(q,j) for q,j in rows.items())
    assert all(auth(q) and SIG(p,8)%q==0 for q in PART)
    f=tuple(sorted(q for q in set(factors(h))|set(PART)|set(O.primes(9000)) if q!=2 and q not in rows and o%q==0))
    s=support(rows,f,auth)
    return [18,h,p,8],ex,rows,f,s


def run(*,details=False,carrier_only=False,cap=2000000):
    assert __debug__
    auth=A.registry();old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth;O.owner_registry=lambda:auth
    try:
        key,ex,rows,f,s=context(auth);args=key,rows,f,(T,S,A.P),s
        if carrier_only:return scan_carrier(*args,details=details,cap=cap)
        a=Axis.exact(A.H,ex,f,banned=s['absent_bases']);b=H18Linear.examine(*args);c=scan_carrier(*args,details=details,cap=cap)
        assert a['scope']==b['scope']==c['scope']==key and {'other','exterior_named'}<=set(a['strict_roles'])
        assert b['closed_interior'] and b['targets']==c['targets'] and c['role']=='exterior_unnamed_linear_euler'
        return dict(scope=key,two_target=a,linear=b,carrier=c,closed=c['closed_exterior'])
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');ap.add_argument('--cap',type=int,default=2000000);a=ap.parse_args()
    z=json.loads(json.dumps(run(details=a.details,carrier_only=a.carrier,cap=a.cap)))
    if a.check:assert z==json.loads((HERE/'H12EightReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
