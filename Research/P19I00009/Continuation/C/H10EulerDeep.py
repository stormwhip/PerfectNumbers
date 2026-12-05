"""Cold h10 fixed Euler remainder: exact daughter square closure."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Axis,H10Euler as A
from Axis import axis,exact
from Scope import PrimeRegistry,SIG,O,scope,factors
from DoubleSupport import support

R=163278035280394649235579333688723153
CHAIN=[[R,-769224765779183333,583264990399,0,[74575157937645155306584018238109120,4966386608087996060519425260370424]],
       [279938000682501769448713,952984176857,20155632483,0,[135646098062487476827584,8794922202855474964634]]]


def run():
    assert __debug__
    r1=A.registry();r2=PrimeRegistry({str(R):CHAIN});auth=lambda a:r1(a) or r2(a)
    h,p,q=A.H,A.P,A.Q; fs=(*A.PART[2],R)
    assert prod(fs)==SIG(q,2) and all(auth(f) for f in fs)
    old=Axis.prime,O.owner_registry;Axis.prime=auth
    try:
        pre=((p,1),(q,2));es,tail=axis(h,R,pre,auth=auth); assert es==[2,4,6,8,10] and tail==24
        out=[]
        for e in es:
            ex=pre+((R,e),);rows=scope(h)|dict(ex);o=prod(SIG(a,k) for a,k in rows.items())
            f=tuple(sorted(a for a in set(factors(h))|set(A.FACT[h][1])|set(fs)|set(O.primes(9000)) if a!=2 and a not in rows and o%a==0))
            s=support(rows,f,auth); w=exact(h,ex,f,banned=s['absent_bases'])
            assert w['scope']==[18,h,p,1,q,2,R,e] and w['closed']
            out.append(dict(scope=w['scope'],support=s,cut=w))
        return dict(scope=[18,h,p,1,q,2],owner=str(R),axis=es,tail=tail,cuts=out,closed=True)
    finally:Axis.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10EulerDeepReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
