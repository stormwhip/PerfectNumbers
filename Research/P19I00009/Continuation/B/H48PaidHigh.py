"""Exact all-role h48 prepaid cuts on three surviving primary heights."""
from argparse import ArgumentParser
from pathlib import Path
from fractions import Fraction
import json
import sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48Paid import evaluate
from H48High import P,SHORT,E,O,R,S,seed,part,prep70
from Roles import known


def fixed_five():
    prep70(2); rows=seed(48);assert 5 in E.split(rows,P)
    rows[P]=5; X,Y,D=E.state(rows)
    assert P%4==1 and sum(e%2 for e in rows.values())==1
    pp=(3,5,7,97,139,646981,4024507,4050847,28476955709,32045068129,40043070799)
    hints=(*SHORT,*pp,378869)
    assert part(S,49)%378869==0 and all(O.owner_registry()(q) for q in hints) and all(D%q==0 for q in hints)
    owners=known(rows,D,hints); abundance=Fraction(Y,X); exponents={}
    for q in owners:
        e=R.C.valuation(D,q);e+=e%2; assert q not in rows and e>=2
        exponents[q]=e; abundance*=Fraction(R.C.sigma(q,e),q**e)
    assert abundance>2
    return dict(scope=[12,48,P,5],closed=True,owners=exponents,lower=[abundance.numerator,abundance.denominator])


def run():
    assert __debug__
    old=[1,2,4,5,6,8,10,12,14,16,18]; cases=[]
    for a,floor,shape in ((14,2698,[94765,0,0,0]),(16,2699,[92503,0,0]),(18,2771,[0,0,0])):
        z=evaluate(a); assert z['scope']==[12,48,P,a] and z['floor']==floor and z['pairs']==shape
        assert z['closed'] and not (z['named'] or z['interior'] or z['free'])
        assert all(ok and not count for ok,count,_ in z['carriers']); cases.append(z)
    cut=[z['scope'][-1] for z in cases]
    return dict(scope=[12,48],owner=P,parent=old,excluded=cut,remaining=sorted(set(old)-set(cut)),cases=cases,whole_closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true',required=True);ap.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
