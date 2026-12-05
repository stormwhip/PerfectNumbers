"""Cold whole cut of exact h10 primary Euler height one (not the h10 cell)."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Axis,H10Euler as A,H10EulerDeep as B
from Axis import axis,exact
from Scope import SIG,O,scope,factors
from DoubleSupport import support
from H20Whole import check

R=279671560934671
FR=(3,13,127,567793,39524671,703671541207)


def fourth():
    assert __debug__
    auth=A.registry(); h,p,q=A.H,A.P,A.Q
    assert R in A.PART[4] and SIG(q,4)%R==0 and all(auth(x) for x in (R,*FR)) and prod(FR)==SIG(R,2)
    old=Axis.prime,O.owner_registry; Axis.prime=auth
    try:
        pre=((p,1),(q,4));es,tail=axis(h,R,pre,auth=auth); assert es==list(range(2,25,2)) and tail==50
        out=[]
        for e in es:
            ex=pre+((R,e),); rows=scope(h)|dict(ex); o=prod(SIG(x,k) for x,k in rows.items())
            f=tuple(sorted(x for x in set(A.FACT[h][1])|set(A.PART[4])|set(FR if e==2 else ())|set(O.primes(9000))|set(factors(h)) if x not in rows and x!=2 and o%x==0))
            s=support(rows,f,auth); z=exact(h,ex,f,banned=s['absent_bases'])
            assert z['scope']==[18,h,p,1,q,4,R,e] and z['closed']
            out.append(dict(scope=z['scope'],support=s,cut=z))
        return dict(scope=[18,h,p,1,q,4],owner=str(R),axis=es,tail=tail,cuts=out,closed=True)
    finally:Axis.prime,O.owner_registry=old


def run():
    assert __debug__
    a=A.run();b=B.run(); c=fourth(); key=[18,A.H,A.P,1]; q=A.Q
    s=[check('H10EulerReceipt.json',a),check('H10EulerDeepReceipt.json',b)]
    assert a['scope']==key and a['owner']==str(q) and a['remaining']==[2,4]
    assert b['scope']==key+[q,2] and b['closed'] and c['scope']==key+[q,4] and c['closed']
    return dict(scope=key,cold_stages=s,remaining=[],fourth=c,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10EulerWholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
