"""Cold h12 primary-six child-four full positive output role certificate."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12SixChild as A,Axis,H18Linear
from Scope import O,SIG,T,S,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

R=155280768035303663038005816605440241251
CHAIN=[[R,1401385813903605581,57,0,[62195690827823571449574387462752777140,49409056577938639002979471839194457838]],
       [2724224000619362509414112820904151503,281337857407813364,33634176660,2724224000619362509414110468044310991,[276610010496384133572586754250907544,830643587603862709565879194910434667]],
       [80995709458206862767092779,-6811134070343,311122891,0,[79032428187186370990884840,28076338934461907334767218]]]
F=(5,770252471,R)


def registry():
    b=A.A.registry();r=PrimeRegistry({str(R):CHAIN});auth=lambda p:b(p) or r(p)
    assert all(auth(p) for p in F) and SIG(A.B,4)==prod(F)
    assert auth(A.B) and SIG(A.A.P,6)%A.B==0
    return auth


def context(auth,extra=()):
    k,ex,rows,f,_=A.context(4,auth,extra);o=prod(SIG(p,e) for p,e in rows.items())
    f=tuple(sorted(set(f)|{p for p in F if p not in rows}));assert all(auth(p) and o%p==0 for p in f)
    return k,ex,rows,f,support(rows,f,auth)


def run(*,details=False):
    assert __debug__
    auth=registry();old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth;O.owner_registry=lambda:auth
    try:
        k,ex,rows,f,s=context(auth); h,p=A.A.H,A.A.P;z=Axis.exact(h,ex,f,banned=s['absent_bases']);assert z['scope']==k
        b=c=None
        if not z['closed']:
            assert {'other','exterior_named'}<=set(z['strict_roles'])
            a=k,rows,f,(T,S,p),s;b=H18Linear.examine(*a);c=scan_carrier(*a,details=details)
            assert b['scope']==c['scope']==k and b['targets']==c['targets'] and c['role']=='exterior_unnamed_linear_euler'
        return dict(scope=k,output_factors=F,support=s,two_target=z,linear=b,carrier=c,
                    closed=z['closed'] or b['closed_interior'] and c['closed_exterior'])
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(details=a.details)))
    if a.check:assert z==json.loads((HERE/'H12SixFourthReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
