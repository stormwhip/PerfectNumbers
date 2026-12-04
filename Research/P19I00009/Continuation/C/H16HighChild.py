"""Cold exact h16 child heights 44,56,60 complete four-role exclusions."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H16SquareRoles import H,P,R
from Axis import exact
from Scope import SIG,S,T,O,factors,prime,scope,init
from DoubleSupport import support
from H18Linear import examine
from H18Carrier import scan_carrier

FACT={14:(3,2707,16981,38011,5611120940081),26:(3,991,2089,2707,38011),
      34:(29,71,197,421,1093,16981,879859,75396495791,5611120940081),
      44:(3,991,2089,2707,16981,38011,5611120940081),
      56:(3,229,457,1483,2707,4447,11059,38011),60:(61,200867257583)}


def context(e):
    assert __debug__ and e in FACT and prime(P) and SIG(S,H)%P==0 and prime(R) and SIG(P,2)%R==0
    init(); rows=scope(H)|{P:2,R:e};o=prod(SIG(p,b) for p,b in rows.items())
    assert all(prime(p) and o%p==0 for p in FACT[e])
    f=tuple(sorted(p for p in set(factors(H))|set(O.primes(5000))|set(FACT[e]) if p!=2 and p not in rows and o%p==0))
    return [18,H,P,2,R,e],rows,f,(T,S,P),support(rows,f,prime)


def run(es=(44,56,60)):
    z=[]
    for e in es:
        a=context(e);key,_,f,_,s=a
        b=exact(H,((P,2),(R,e)),f,banned=s['absent_bases'])
        assert b['scope']==key and {'other','exterior_named'}<=set(b['strict_roles'])
        c=examine(*a);assert c['scope']==key
        closed=c['closed_interior'] and c['closed_exterior']
        assert closed if e>=44 else not closed
        z.append(dict(scope=key,two_target=b,linear=c,closed=closed))
    return dict(scope=[18,H,P,2],cuts=z,exact_heights_excluded=[w['scope'][-1] for w in z if w['closed']])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,nargs='*');ap.add_argument('--carrier',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    if a.carrier:
        assert len(a.e)==1 and not a.check
        z=scan_carrier(*context(a.e[0]),details=True)
    else:
        z=json.loads(json.dumps(run(tuple(a.e) or (44,56,60))))
        if a.check:assert z==json.loads((HERE/'H16HighChildReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
