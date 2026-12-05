"""Cold exact h10 primary-four child-ten both anonymous role closures."""
from argparse import ArgumentParser
from fractions import Fraction
from itertools import product
from math import lcm,prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Axis,H10FourChild as A,H18Linear as L
from H10Band import certify
from Scope import O,T,S


def interior(rows,known,s,ts):
    X,D,raw,J,ts,g,blocks=L.bank(rows,known,ts,s['absent_bases']);G=prod(r for _,_,r in blocks);out=[]
    for d,Z,r in blocks:
        if r==1 or X*D*J*(G//r)>L.B:continue
        k=lcm(4,2*d)
        for v in product(*(range(b+1) for b in g)):
            M=prod(p**j for p,j in zip(ts,v));lo=max(5,2*M-1);hi=min(Z,int(Fraction(L.B*M*M,raw)))
            if lo>hi:continue
            u,w=L.crt(-1,M,1,k),L.crt(-Z,M,Z,k);m=lcm(M,k)
            if None in (u,w):continue
            b=L.rectangle(Z,m,u,w,lo,hi)
            if b is None:continue
            l,h,c,W=b;n=1+(h-l)//m;t=1+(W-c)//m
            if L.square_count(Z,l,c,m,n,t):
                assert d==19;out.append([2,list(v),u,lo,hi,Z,m,*b,n,t])
    return out


def run():
    assert __debug__
    z=A.run((10,))['cuts'][0];b=z['linear']; k=z['scope']; assert {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
    auth=A.A.registry();old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        a,_,rows,f,s=A.context(10,auth); assert a==k and s==b['support'];ii=interior(rows,f,s,(T,S,A.A.P))
    finally:Axis.prime,L.prime,O.owner_registry=old
    assert len(ii)==sum(x['interior_boxes'] for x in b['interior'])==8
    i=certify(ii,json.loads((HERE/'H10FourTenInteriorPolys.json').read_bytes()),(5,4));assert i['bands']==221 and i['closed']
    c=A.run((10,),carrier=True,details=True);assert c['scope']==b['scope']==k and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    assert c['sources'][1]['source']==1 and all(x['closed'] for j,x in enumerate(c['sources']) if j!=1)
    t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[x] for x in ('guarded','hit_guard','divisors'))
    w=t.pop('wide');assert len(w)==t['oversize']==50 and sum(q[0]==2 for q in w)==34
    e=certify(w,json.loads((HERE/'H10FourTenExteriorPolys.json').read_bytes()),(1000,1));assert e['bands']==1194 and e['closed']
    return dict(scope=k,two_target=z['two_target'],linear=b,carrier=c,interior_certificate=i,exterior_certificate=e,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10FourTenReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
