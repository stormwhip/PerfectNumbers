"""Cold exact h16 child cuts at 42,46,58,66, and terminal scope 16."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16LargeChild as A,Axis,H18Linear
from Scope import O,SIG,prime,PrimeRegistry,scope,T,S
from DoubleSupport import support
from H18Carrier import scan_carrier

F={16:(175475890440733,469634453794248703878828570827691758806429593698182277),
   42:(173,947,61049767,1902481429717904523007516213009718675070549551643672877939359053666582616555333556853176688296316847730982753181301452707656033785978740893086234636443754302933967403),
   46:(941,29611,55662289),58:(30091,162689878277),66:(42807641,)}


def run(*,carrier=False,details=False):
    assert __debug__
    r=PrimeRegistry(json.loads((HERE/'H16ExtraPrimes.json').read_bytes()));auth=lambda p:prime(p) or r(p)
    old=Axis.prime,H18Linear.prime,O.owner_registry;Axis.prime=H18Linear.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,q=A.H,A.P,A.R
        assert auth(p) and SIG(S,h)%p==0 and auth(q) and SIG(p,2)%q==0
        assert all(auth(x) and SIG(q,e)%x==0 for e,qs in F.items() for x in qs)
        out=[]
        for e in (16,) if carrier else (42,46,58,66):
            k=[18,h,p,2,q,e];ex=((p,2),(q,e));rows=scope(h)|dict(ex);o=prod(SIG(x,v) for x,v in rows.items())
            f=tuple(sorted({103,443,46328231,57608503197161083}|set(F[e])));assert all(auth(x) and x not in rows and o%x==0 for x in f)
            s=support(rows,f,auth);z=Axis.exact(h,ex,f,banned=s['absent_bases']);assert z['scope']==k
            b=None
            if not z['closed']:
                assert {'other','exterior_named'}<=set(z['strict_roles']);a=k,rows,f,(T,S,p),s
                b=H18Linear.examine(*a);assert b['scope']==k and b['closed_interior']
                if carrier:
                    c=scan_carrier(*a,details=details); assert c['scope']==k and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
                    return dict(scope=k,two_target=z,linear=b,carrier=c,closed=c['closed_exterior'])
                assert b['closed_exterior']
            out.append(dict(scope=k,support=s,two_target=z,linear=b,closed=True))
        assert not carrier
        return dict(scope=[18,h,p,2],cuts=out,exact_heights_excluded=[w['scope'][-1] for w in out])
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/('H16ExtraCarrierReceipt.json' if a.carrier else 'H16ExtraReceipt.json')).read_bytes())
    print(json.dumps(z,indent=2))
