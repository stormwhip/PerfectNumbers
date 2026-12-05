"""Cold h10 exact primary-four child-six full authenticated output closure."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10FourChild as A,Axis,H18Linear
from Scope import O,SIG,T,S
from DoubleSupport import support
from H18Carrier import scan_carrier

F=(29,211,18803,166237,689962631,13112229136023415553)


def run():
    assert __debug__
    au=A.A.registry();old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=au;O.owner_registry=lambda:au
    try:
        h,p=A.A.H,A.A.P;k,x,rows,f,_=A.context(6,au)
        assert au(A.B) and SIG(p,4)%A.B==0 and all(au(q) for q in F) and SIG(A.B,6)==prod(F)
        f=tuple(sorted(set(f)|set(F)));s=support(rows,f,au);z=Axis.exact(h,x,f,banned=s['absent_bases'])
        assert z['scope']==k and {'other','exterior_named'}<=set(z['strict_roles']);a=k,rows,f,(T,S,p),s
        b=H18Linear.examine(*a);c=scan_carrier(*a);assert c['scope']==b['scope']==k and c['targets']==b['targets']
        assert b['closed_interior'] and c['role']=='exterior_unnamed_linear_euler' and c['closed_exterior']
        return dict(scope=k,output_factors=F,two_target=z,linear=b,carrier=c,closed=True)
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10FourSixReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
