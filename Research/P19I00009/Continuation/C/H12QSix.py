"""Cold exact h12 P² daughter sixth-power terminal compulsory-owner cut."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A,Axis,H18Linear
from Scope import O,scope,SIG,factors,T,S,PrimeRegistry
from DoubleSupport import support

B=6129569140843
D=158692743413630527249
CHAIN=[[D,-25009456067,4353843301,0,[105275449136770404210,60716911412879675322]]]
PART={2:(3,78919,D),4:(11,),6:(7,43,1212877,2045191,1697192771),10:(2518429,),12:(79,)}


def run():
    assert __debug__
    r=A.registry();c=PrimeRegistry({str(D):CHAIN});auth=lambda p:r(p) or c(p)
    assert all(auth(q) and SIG(B,j)%q==0 for j,qs in PART.items() for q in qs)
    old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth
    try:
        h=A.H;k,ex,_,f,_=A.context(6,auth);es,tail=Axis.axis(h,B,ex,auth=auth);assert es==list(range(2,19,2)) and tail==37
        out=[]
        for e in es:
            u=ex+((B,e),); row=scope(h)|dict(u);o=prod(SIG(p,j) for p,j in row.items())
            rs=set(factors(h))|set(f)|set(O.primes(5000))|{p for j,ps in PART.items() if (e+1)%(j+1)==0 for p in ps}
            fs=tuple(sorted(p for p in rs if p!=2 and p not in row and o%p==0)); s=support(row,fs,auth)
            z=Axis.exact(h,u,fs,banned=s['absent_bases']);assert z['scope']==k+[B,e]
            w=None
            if not z['closed']:
                assert {'other','exterior_named'}<=set(z['strict_roles'])
                w=H18Linear.examine(z['scope'],row,fs,(T,S,A.Q),s)
                assert w['scope']==z['scope'] and w['closed_interior'] and w['closed_exterior']
            out.append(dict(scope=z['scope'],support=s,two_target=z,linear=w,closed=True))
        return dict(scope=k,owner=str(B),axis=es,tail=tail,cuts=out,closed=True)
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12QSixReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
