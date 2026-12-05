"""Cold interior-box scoped exclusions for f18/h2 (selected descendants)."""
from argparse import ArgumentParser
from fractions import Fraction
from itertools import product
from math import lcm,prod
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Desc as D,H18Linear as L
from Scope import B
from H10Band import certify


def interior(key,rows,known,targets,s):
    X,F,raw,J,ts,g,bs=L.bank(rows,known,targets,s['absent_bases'],s.get('height_lower_bounds',()));G=prod(r for _,_,r in bs);w=[]
    for d,Z,r in bs:
        if r==1 or X*F*J*(G//r)>B:continue
        a=lcm(4,2*d)
        for v in product(*(range(b+1) for b in g)):
            M=prod(q**j for q,j in zip(ts,v));lo=max(5,2*M-1);hi=min(Z,int(Fraction(B*M*M,raw)))
            if lo>hi:continue
            q,c=L.crt(-1,M,1,a),L.crt(-Z,M,Z,a);m=lcm(M,a)
            if None in (q,c):continue
            u=L.rectangle(Z,m,q,c,lo,hi)
            if u is None:continue
            l,h,c,W=u;n=1+(h-l)//m;t=1+(W-c)//m
            if L.square_count(Z,l,c,m,n,t):w.append([2,list(v),q,lo,hi,Z,m,*u,n,t])
    return key,ts,w


def run(v,e,*,boxes_only=False):
    assert __debug__ and ((v,e) in ((4,28),(4,30),(6,14),(6,16)) or (v,e)==(18,2) and boxes_only)
    z=interior if v!=18 else lambda k,r,kn,ts,s:interior(k,r,kn,(*ts[:2],D.Q[18]),s)
    k2,ts,w=D.run(v,heights=(e,),inspect=z)
    if boxes_only:return dict(scope=k2,boxes=w)
    z=D.run(v,heights=(e,))['cuts'][0];b=z['linear'];k=z['scope']
    assert {'other','exterior_named'}<=set(z['two_target']['strict_roles']) and b['closed_exterior']
    assert k==k2==b['scope'] and ts==b['targets'] and len(w)==sum(x['interior_boxes'] for x in b['interior'])
    k0=f'H2Desc{v}Interior{e}';q=certify(w,json.loads((HERE/(k0+'Polys.json')).read_bytes()),(2,1));assert q['closed']
    return dict(scope=k,two_target=z['two_target'],linear=b,certificate=q,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int);ap.add_argument('e',type=int);ap.add_argument('--boxes',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run(a.v,a.e,boxes_only=a.boxes)))
    if a.check:assert not a.boxes and z==json.loads((HERE/f'H2Desc{a.v}Interior{a.e}Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
