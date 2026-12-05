"""Cold h16 exact child-fourteen authenticated tertiary axis and last carrier."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Post as A,Axis,H18Linear as L
from Scope import O,SIG,scope,factors,T,S,prime,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier
from H14Lattice import certify

Q=95447935451095826049344641621
F=(3,2707,38011,16981,5611120940081,95101,Q)
G={2:(3,13),4:(5,11,31,50321),6:(43,),8:(19,181),10:(463,)}


def run(*,carrier=False,details=False):
    assert __debug__
    reg=PrimeRegistry(json.loads((HERE/'H16Child14Prime.json').read_bytes()));auth=lambda p:prime(p) or reg(p)
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,r=A.A.H,A.A.P,A.A.R;assert auth(p) and SIG(S,h)%p==0 and auth(r) and SIG(p,2)%r==0
        assert SIG(r,14)==prod(F) and all(auth(x) for x in F) and all(auth(x) and SIG(Q,e)%x==0 for e,ps in G.items() for x in ps)
        k=[18,h,p,2,r,14];x=((p,2),(r,14));_,_,_,base,_=A.context(14,auth);es,tail=Axis.axis(h,Q,x,auth=auth)
        assert es==[1,2,4,5,6,8,9,10] and tail==22
        out=[]
        for e in (2,) if carrier else es:
            z=x+((Q,e),);rows=scope(h)|dict(z);o=prod(SIG(q,j) for q,j in rows.items());g=k+[Q,e]
            known=set(base)|set(F)|set(O.primes(3000))|{q for v,ps in G.items() if (e+1)%(v+1)==0 for q in ps}
            f=tuple(sorted(q for q in known if q not in rows and o%q==0));s=support(rows,f,auth);a=g,rows,f,(T,S,p),s
            if carrier:return scan_carrier(*a,details=details)
            q=Axis.exact(h,z,f,banned=s['absent_bases']); assert q['scope']==g
            b=c=None;closed=q['closed'] or s['abundant']
            if not closed:
                assert {'other','exterior_named'}<=set(q['strict_roles'])
                b=L.examine(*a);assert b['scope']==g and b['closed_interior'];closed=b['closed_exterior']
                if not closed:
                    assert e==2;c=scan_carrier(*a,details=True)
                    assert c['scope']==g and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
                    assert c['sources'][1]['source']==1 and all(v['closed'] for j,v in enumerate(c['sources']) if j!=1)
                    t=c['sources'][1]['scan'];assert t['index']==19 and not any(t[f] for f in ('guarded','hit_guard','divisors'))
                    w=t.pop('wide');assert len(w)==t['oversize'];u=None
                    if w:u=certify(w,json.loads((HERE/'H16Child14Polys.json').read_bytes()));assert not u['remaining']
                    else:assert c['closed_exterior']
                    c=dict(carrier=c,certificate=u);closed=True
            assert closed;out.append(dict(scope=g,support=s,two_target=q,linear=b,terminal=c,closed=True))
        return dict(scope=k,owner=str(Q),axis=es,tail=tail,cuts=out,remaining=[],closed=True)
    finally:Axis.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/'H16Child14Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
