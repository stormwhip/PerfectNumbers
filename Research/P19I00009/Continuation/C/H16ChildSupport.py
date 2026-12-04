"""Strict support cuts of exact h16 v17569 child heights."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys
from math import prod

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H16SquareRoles import H,P,R
from Axis import exact
from Scope import init,scope,prime,S,SIG
from DoubleSupport import support

# Every proposed owner is independently checked by exact multiplication/valuation.
FACT={20:(3,29,43,71,103,197,443,1093,2707,38011,879859,75396495791),
      62:(3,29,43,71,103,197,443,991,1093,2089,2707,38011,879859,75396495791),
      68:(3,103,139,443,691,1979,2707,4003,38011,113531841967),
      74:(3,103,443,751,2707,16981,38011,5611120940081),
      78:(103,443,54037,8723497,147808278257)}


def run():
    assert __debug__ and prime(P) and SIG(S,H)%P==0 and prime(R) and SIG(P,2)%R==0
    init(); cuts=[]
    for e,own in FACT.items():
        extra=((P,2),(R,e)); rows=scope(H)|dict(extra); out=prod(SIG(p,a) for p,a in rows.items())
        assert all(prime(p) and p not in rows and out%p==0 for p in own)
        s=support(rows,own,prime); z=exact(H,extra,own,banned=s['absent_bases'])
        assert z['scope']==[18,H,P,2,R,e]
        assert z['closed']==(e!=20) and {'other','exterior_named'}<=set(z['strict_roles'])
        cuts.append(dict(scope=z['scope'],support=s,cut=z))
    return dict(scope=[18,H,P,2],owner=R,cuts=cuts,excluded_exact=[z['scope'][-1] for z in cuts if z['cut']['closed']])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H16ChildSupportReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
