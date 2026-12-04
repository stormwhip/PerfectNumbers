"""Cold exact h16 R4/R6 tertiary-square fourth-owner axes (partial)."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Children46 as A,H16Post as P,Axis,H18Linear as L
from Scope import T,S,O,scope,prime,SIG,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

Q={4:7020147907,6:299191135665140905867}
F={4:{2:(3,3457,37549,310741,407263),4:(11,220796591249025423601004955865204676491),6:(71,1685851145708506574550757948830242308137861197666051184467),8:(127,14851),12:(53,4252116003451993),18:(2927,20285921)},
   6:{2:(3,7),4:(31,548501),6:(29,119869,206341913363464746996076161162425556222939018604333642283340847952887669512896621051668265484011459575887768252014117),8:(73,109,127,307),10:(23,),12:(677,11831,33007553879,87867760501)}}
DOM={4:(list(range(2,33,2)),66),6:(list(range(2,15,2)),32)}


def run(v,*,carrier=None,details=False,interior=None):
    assert __debug__ and v in Q
    data={}
    for n in ('H16Child4Prime.json','H16Child6Primes.json','H16Fourth46Primes.json'):data.update(json.loads((HERE/n).read_bytes()))
    reg=PrimeRegistry(data);auth=lambda q:prime(q) or reg(q)
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,r=P.A.H,P.A.P,P.A.R;t=A.Q[v];q=Q[v];x=((p,2),(r,v),(t,2)); k=[18,h,p,2,r,v,t,2]
        assert auth(p) and SIG(S,h)%p==0 and auth(r) and SIG(p,2)%r==0 and auth(t) and SIG(r,v)%t==0
        assert SIG(t,2)==prod(A.G[v][2]) and q in A.G[v][2] and all(auth(a) for a in A.G[v][2])
        assert all(auth(a) and SIG(q,e)%a==0 for e,ps in F[v].items() for a in ps)
        asserted=(2,4,6) if v==4 else (6,)
        assert all(SIG(q,e)==prod(F[v][e]) for e in asserted)
        _,_,_,base,_=P.context(v,auth);es,tail=Axis.axis(h,q,x,auth=auth);assert (es,tail)==DOM[v]
        out=[]
        assert carrier is None or interior is None
        limited=carrier if carrier is not None else interior
        for e in es if limited is None else (limited,):
            z=x+((q,e),);rows=scope(h)|dict(z);o=prod(SIG(a,b) for a,b in rows.items()); key=k+[q,e]
            known=set(base)|set(A.G[v][2])|set(O.primes(3000))|{a for j,ps in F[v].items() if (e+1)%(j+1)==0 for a in ps}
            f=tuple(sorted(a for a in known if a not in rows and o%a==0));s=support(rows,f,auth);a=key,rows,f,(T,S,p),s
            if carrier is not None:
                assert e in es
                return scan_carrier(*a,details=details)
            if interior is not None:
                from H16PostTen import interior as boxes
                assert e in es
                return dict(scope=key,boxes=boxes(rows,f,s,(T,S,p)))
            w=Axis.exact(h,z,f,banned=s['absent_bases']);assert w['scope']==key
            b=None;closed=w['closed'] or s['abundant']
            if not closed and {'other','exterior_named'}<=set(w.get('strict_roles',())):
                b=L.examine(*a);assert b['scope']==key;closed=b['closed_interior'] and b['closed_exterior']
            out.append(dict(scope=key,support=s,two_target=w,linear=b,closed=closed))
        return dict(scope=k,owner=str(q),axis=es,tail=tail,cuts=out,remaining=[w['scope'][-1] for w in out if not w['closed']])
    finally:Axis.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(Q));ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');a=ap.parse_args()
    z=run(a.v,carrier=a.carrier,details=a.details);print(json.dumps(z,indent=2))
