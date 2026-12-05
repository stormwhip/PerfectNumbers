"""Cold h10 primary-square daughter low even typed carrier proof."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10Square as A,H10Euler,Axis,H18Linear
from Scope import O,T,S
from H18Carrier import scan_carrier


def run(e,*,details=False):
    assert __debug__ and e in (4,6)
    auth=A.registry();old=Axis.prime,H18Linear.prime,O.owner_registry
    Axis.prime=H18Linear.prime=auth;O.owner_registry=lambda:auth
    try:
        key,ex,rows,f,s=A.context(e,auth); h=H10Euler.H; a=Axis.exact(h,ex,f,banned=s['absent_bases'])
        assert {'other','exterior_named'}<=set(a['strict_roles']) and a['scope']==key
        args=key,rows,f,(T,S,A.Q),s;b=H18Linear.examine(*args); c=scan_carrier(*args,details=details)
        assert b['scope']==c['scope']==key and b['targets']==c['targets'] and c['role']=='exterior_unnamed_linear_euler'
        return dict(scope=key,two_target=a,linear=b,carrier=c,closed=b['closed_interior'] and c['closed_exterior'])
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,choices=(4,6));ap.add_argument('--check',action='store_true');ap.add_argument('--details',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(a.e,details=a.details)))
    if a.check:assert z==json.loads((HERE/f'H10SquareEven{a.e}Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
