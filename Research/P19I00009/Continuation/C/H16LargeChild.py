"""Cold exact h16 compulsory child high cuts using seven proven output primes."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H16SquareRoles import H,P,R
import Axis,H18Linear
from Scope import SIG,S,T,O,prime,scope,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

F={12:(103,443,1249,12473761,46328231,57608503197161083,55517432998448594397607675961880306609229),
   18:(103,229,443,11059,46328231,57608503197161083,10044310988274182487904601419621943885920801941437687195988771109647661),
   22:(103,139,443,1979,46328231,113531841967,57608503197161083,77603513429170219501517314293104211930203661133885424864995918702262976083953),
   30:(103,443,23251,220907,2034841,46328231,137070407,57608503197161083,612896154899236175029),
   40:(103,443,46328231,57608503197161083,3677900898208646157789336915143950093),
   52:(103,443,46328231,57608503197161083,675898422939905757773),
   70:(103,443,569,2131,12071,46328231,57608503197161083,113607883141493374637),
   72:(103,439,443,4783837,5272061,46328231,57608503197161083)}
DONE=(22,40,52,70,72)


def context(e,auth):
    assert __debug__ and prime(P) and SIG(S,H)%P==0 and prime(R) and SIG(P,2)%R==0
    rows=scope(H)|{P:2,R:e};o=prod(SIG(p,b) for p,b in rows.items()); own=F[e]
    assert all(p not in rows and auth(p) and o%p==0 for p in own)
    return [18,H,P,2,R,e],rows,own,(T,S,P),support(rows,own,auth)


def run(es=DONE,*,carrier=False,details=False):
    assert __debug__
    reg=PrimeRegistry(json.loads((HERE/'H16LargePrimes.json').read_bytes())); auth=lambda p:prime(p) or reg(p)
    old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth; O.owner_registry=lambda:auth
    try:
        out=[]
        for e in es:
            a=context(e,auth);key,_,f,_,s=a
            if carrier:
                assert len(es)==1
                return scan_carrier(*a,details=details)
            z=Axis.exact(H,((P,2),(R,e)),f,banned=s['absent_bases']);assert z['scope']==key
            b=None
            if not z['closed']:
                assert {'other','exterior_named'}<=set(z['strict_roles'])
                b=H18Linear.examine(*a);assert b['scope']==key
            closed=z['closed'] or b['closed_interior'] and b['closed_exterior']
            assert closed==(e in DONE)
            out.append(dict(scope=key,support=s,two_target=z,linear=b,closed=closed))
        return dict(scope=[18,H,P,2],cuts=out,exact_heights_excluded=[w['scope'][-1] for w in out if w['closed']])
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,nargs='*');ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(tuple(a.e) or DONE,carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/'H16LargeChildReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
