"""Cold exact h10 primary-six four-role proof with authenticated partial output."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10Euler as A,Axis,H18Linear
from Scope import SIG,O,scope,factors,T,S
from DoubleSupport import support
from H18Carrier import scan_carrier

PART=(58129,409952407663)


def run(*,details=False):
    assert __debug__
    auth=A.registry();old=Axis.prime,H18Linear.prime,O.owner_registry
    Axis.prime=H18Linear.prime=auth;O.owner_registry=lambda:auth
    try:
        p,h=A.P,A.H; rows=scope(h)|{p:6}; out=prod(SIG(r,e) for r,e in rows.items())
        assert all(auth(r) and SIG(p,6)%r==0 for r in PART)
        f=tuple(sorted(r for r in set(factors(h))|set(PART)|set(O.primes(9000)) if r not in rows and r!=2 and out%r==0))
        s=support(rows,f,auth); a=Axis.exact(h,((p,6),),f,banned=s['absent_bases']); key=[18,h,p,6]
        assert a['scope']==key and {'other','exterior_named'}<=set(a['strict_roles'])
        args=(key,rows,f,(T,S,p),s)
        b=H18Linear.examine(*args);c=scan_carrier(*args,details=details)
        assert b['scope']==c['scope']==key and b['targets']==c['targets'] and b['closed_interior']
        assert c['role']=='exterior_unnamed_linear_euler'
        return dict(scope=key,support=s,two_target=a,linear=b,carrier=c,closed=c['closed_exterior'])
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');ap.add_argument('--details',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(details=a.details)))
    if a.check:assert z==json.loads((HERE/'H10SixReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
