"""Cold h10 final primary-four exact cuts at 7464881 heights 1,5,9,12."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10FourChild as A,Axis,H18Linear
from Scope import O,SIG,T,S,PrimeRegistry
from DoubleSupport import support

R=54737807577264866463221996629752102805158884387859867638107281612355808994786799
F={2:(2046962341,),9:(58481,),12:(547,R)}


def run():
    assert __debug__
    ar=A.A.registry();r=PrimeRegistry(json.loads((HERE/'H10FourLowPrime.json').read_bytes()));auth=lambda p:ar(p) or r(p)
    old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p=A.A.H,A.A.P
        assert auth(A.B) and SIG(p,4)%A.B==0 and all(auth(q) and SIG(A.B,e)%q==0 for e,d in F.items() for q in d)
        assert SIG(A.B,12)==547*R and SIG(A.B,2)==7*3889*2046962341
        out=[]
        for e in (1,5,9,12):
            k,ex,rows,f,_=A.context(e,auth);o=prod(SIG(q,j) for q,j in rows.items())
            f=tuple(sorted(set(f)|{q for j,d in F.items() if (e+1)%(j+1)==0 for q in d})); assert all(o%q==0 for q in f)
            s=support(rows,f,auth);a=Axis.exact(h,ex,f,banned=s['absent_bases']);assert a['scope']==k
            c=None
            if e!=12:
                assert s['abundant']
            else:
                assert {'other','exterior_named'}<=set(a['strict_roles'])
                c=H18Linear.examine(k,rows,f,(T,S,p),s);assert c['scope']==k and c['closed_interior'] and c['closed_exterior']
            out.append(dict(scope=k,support=s,two_target=a,linear=c,closed=True))
        return dict(scope=[18,h,p,4],cuts=out,exact_heights_excluded=[1,5,9,12])
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10FourLowReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
