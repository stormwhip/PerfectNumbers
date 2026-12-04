"""Cold exact h12 P^2 daughter Euler height-one exclusion."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A,Axis
from Scope import O,scope,SIG,factors
from DoubleSupport import support

B=426358516359917
FB=(495939131,8827269361,B)


def run():
    assert __debug__
    auth=A.registry(); assert all(auth(q) for q in FB) and SIG(A.Q,1)==2*prod(FB)
    old=Axis.prime,O.owner_registry;Axis.prime=auth
    try:
        ex=((A.P,2),(A.Q,1)); es,tail=Axis.axis(A.H,B,ex,auth=auth); assert es==list(range(2,27,2)) and tail==56
        k=[18,A.H,A.P,2,A.Q,1]; cuts=[]
        for e in es:
            x=ex+((B,e),);rows=scope(A.H)|dict(x);o=prod(SIG(p,j) for p,j in rows.items())
            f=tuple(sorted(p for p in set(factors(A.H))|set(FB)|set(O.primes(5000)) if p!=2 and p not in rows and o%p==0))
            s=support(rows,f,auth);r=Axis.exact(A.H,x,f,banned=s['absent_bases'])
            assert r['scope']==k+[B,e] and r['closed']
            cuts.append(dict(scope=r['scope'],support=s,cut=r))
        return dict(scope=k,owner=str(B),axis=es,tail=tail,cuts=cuts,closed=True)
    finally:Axis.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12QEulerReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
