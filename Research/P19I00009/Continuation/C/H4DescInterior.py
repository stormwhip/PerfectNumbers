"""Cold h4 primary-fourth descendant at height 22: three interior CRT boxes."""
from argparse import ArgumentParser
from fractions import Fraction
from itertools import product
from math import lcm,prod
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H4Desc as D,H18Linear as L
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


def run():
    assert __debug__
    z=D.run(4,heights=(22,))['cuts'][0];b=z['linear'];k=z['scope']
    assert {'other','exterior_named'}<=set(z['two_target']['strict_roles']) and b['closed_exterior']
    k2,ts,w=D.run(4,heights=(22,),inspect=interior);assert k==k2==b['scope'] and ts==b['targets']
    assert len(w)==sum(x['interior_boxes'] for x in b['interior'])==3
    q=certify(w,json.loads((HERE/'H4Desc4Interior22Polys.json').read_bytes()),(5,4));assert q['bands']==157 and q['closed']
    return dict(scope=k,two_target=z['two_target'],linear=b,certificate=q,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H4Desc4Interior22Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
