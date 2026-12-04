"""Cold h16 exact primary-square child-ten, covering both anonymous roles."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod,lcm
from fractions import Fraction
from itertools import product
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Post as A,H18Linear as L,Axis
from H10Band import certify
from Scope import O,PrimeRegistry,T,S,B,prime


def interior(rows,f,s,ts):
    X,D,raw,J,ts,g,bs=L.bank(rows,f,ts,s['absent_bases']);G=prod(r for _,_,r in bs);w=[]
    for d,Z,r in bs:
        if r==1 or X*D*J*(G//r)>B:continue
        a=lcm(4,2*d)
        for v in product(*(range(b+1) for b in g)):
            M=prod(q**j for q,j in zip(ts,v));lo=max(5,2*M-1);hi=min(Z,int(Fraction(B*M*M,raw)))
            if lo>hi:continue
            q,c=L.crt(-1,M,1,a),L.crt(-Z,M,Z,a);m=lcm(M,a)
            if None in (q,c):continue
            u=L.rectangle(Z,m,q,c,lo,hi)
            if u is None:continue
            l,h,c,W=u;n=1+(h-l)//m;t=1+(W-c)//m
            if L.square_count(Z,l,c,m,n,t):
                assert d==19;w.append([2,list(v),q,lo,hi,Z,m,*u,n,t])
    return w


def run():
    assert __debug__
    z=A.run((10,))['cuts'][0]; b=z['linear']; k=z['scope']; assert {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
    p={}
    for name in ('H16LargePrimes.json','H16PostPrimes.json'):p.update(json.loads((HERE/name).read_bytes()))
    r=PrimeRegistry(p); auth=lambda q:prime(q) or r(q)
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        w,_,rows,f,s=A.context(10,auth); assert w==k and s==b['support'];i=interior(rows,f,s,(T,S,A.A.P))
    finally:Axis.prime,L.prime,O.owner_registry=old
    assert len(i)==sum(x['interior_boxes'] for x in b['interior'])==13
    ci=certify(i,json.loads((HERE/'H16PostTenInteriorPolys.json').read_bytes()),(5,4));assert ci['bands']==1099 and ci['closed']
    c=A.run((10,),carrier=True,details=True);assert c['scope']==k==b['scope'] and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    assert c['sources'][1]['source']==1 and all(t['closed'] for j,t in enumerate(c['sources']) if j!=1)
    t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[f] for f in ('guarded','hit_guard','divisors'))
    v=t.pop('wide');assert len(v)==t['oversize']==70 and all(w[0]==2 for w in v)
    ce=certify(v,json.loads((HERE/'H16PostTenExteriorPolys.json').read_bytes()),(1000,1));assert ce['bands']==2506 and ce['closed']
    return dict(scope=k,two_target=z['two_target'],linear=b,carrier=c,interior_certificate=ci,exterior_certificate=ce,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H16PostTenReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
