"""Cold h10 chi-square exact 2046962341 Euler-one support closure."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Axis,H10FourTertiary as A
from Scope import O,SIG
from DoubleSupport import support


def run():
    assert __debug__
    auth=A.A.A.registry();old=Axis.prime,O.owner_registry;Axis.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p=A.A.A.H,A.A.A.P;D=A.R[2]
        assert auth(A.A.B) and SIG(p,4)%A.A.B==0 and SIG(A.A.B,2)==prod(A.F[2]) and auth(D)
        assert SIG(D,1)==2*151*6778021 and all(auth(q) for q in (151,6778021))
        k,x,rows,f,_=A.context(2,1,auth);f=tuple(sorted(set(f)|{6778021}));s=support(rows,f,auth)
        assert s['absent_bases']==[3] and not s['abundant']
        z=Axis.exact(h,x,f,banned=s['absent_bases']);assert z['scope']==k and z['closed'] and z['strict_roles']==['other'] and z['floors']['other']==2408
        return dict(scope=k,output_factors=[2,151,6778021],support=s,bound=z,closed=True)
    finally:Axis.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10FourThirdEulerReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
