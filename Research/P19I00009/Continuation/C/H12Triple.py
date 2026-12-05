"""Cold exact h12 third-owner support and typed terminal price for the double square."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A
import Axis,H18Linear
from Scope import O,SIG,T,S,PrimeRegistry
from Axis import exact
from DoubleSupport import support
from H18Linear import examine
from H18Carrier import scan_carrier
from H20Whole import check

D=9371752959880896654573595321
CHAIN=[[D,148728189946154,326795952,0,[4057306548571436769405371960,3116032094711035569707911517]],
       [28677689862819194059,-9978859453,149341683,0,[21114732480773206874,4516365725812535201]]]
SQ=(3,4549,1123597,192047571897127909,1009608893300908423,D)
PART={2:SQ,4:(11,31,30911),6:(7,1149192437,233018286398423),8:SQ,10:()}


def registry():
    base=A.registry(); r=PrimeRegistry({str(D):CHAIN});auth=lambda q:base(q) or r(q)
    assert prod(SQ)==SIG(A.R,2) and all(auth(q) for q in SQ)
    assert all(auth(q) and SIG(A.R,e)%q==0 for e,ps in PART.items() for q in ps)
    return auth


def context(e,auth):
    key,ex,rows,k,_=A.context(2,auth,((A.R,e),))
    o=prod(SIG(p,b) for p,b in rows.items())
    f=tuple(sorted({p for p in (*k,*PART[e]) if o%p==0 and p not in rows}));assert all(auth(p) for p in f)
    return key,ex,rows,f,support(rows,f,auth)


def run():
    assert __debug__
    a=A.run(); p=check('H12SquareReceipt.json',a); g=a['granddaughter']
    assert g['scope']==[18,A.H,A.P,2,A.Q,2] and g['axis']==list(PART) and g['owner']==str(A.R) and g['tail']==21
    auth=registry();old=Axis.prime,H18Linear.prime,O.owner_registry
    Axis.prime=H18Linear.prime=auth; O.owner_registry=lambda:auth
    try:
        out=[]
        for e in g['axis']:
            k,ex,rows,f,s=context(e,auth);z=exact(A.H,ex,f,banned=s['absent_bases']);assert z['scope']==k
            w=examine(k,rows,f,(T,S,A.R),s) if not z['closed'] else None
            if w is not None:assert {'other','exterior_named'}<=set(z['strict_roles']) and w['scope']==k
            x=z['closed'] or w['closed_interior'] and w['closed_exterior']
            out.append(dict(scope=k,support=s,two_target=z,linear=w,closed=x))
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old
    return dict(scope=g['scope'],owner=g['owner'],axis=g['axis'],tail=g['tail'],axis_stage=p,cuts=out,
                remaining=[w['scope'][-1] for w in out if not w['closed']])


def carrier(*,details=False):
    assert __debug__
    auth=registry();old=H18Linear.prime,O.owner_registry;H18Linear.prime=auth; O.owner_registry=lambda:auth
    try:
        k,_,rows,f,s=context(2,auth)
        return scan_carrier(k,rows,f,(T,S,A.R),s,details=details)
    finally:H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(carrier(details=a.details) if a.carrier else run()))
    if a.check:assert z==json.loads((HERE/f'H12Triple{"Carrier" if a.carrier else ""}Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
