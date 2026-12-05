"""Cold h16 child-four/six tertiary axes and typed residuals (partial)."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Post as A,Axis,H18Linear as L
from Scope import O,SIG,scope,T,S,prime,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

Q={4:5611120940081,6:75396495791}
G={4:{1:(3,7,179,281,2656079),2:(67,2521609,26546083,7020147907),4:(5,854450673211,19982020255091,11611868854726691481857761),6:(197,293860933668302687)},
   6:{2:(19,299191135665140905867),4:(5,31,991),6:(7,1597,5741,2862308673441475489594483561925157284521681969651066242623),10:(11,9241,360823,861649698779,73038398722021921)}}
DOM={4:([1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26],54),6:(list(range(2,31,2)),62)}


def run(v,*,carrier=None,details=False):
    assert __debug__ and v in Q
    data=json.loads((HERE/'H16Child4Prime.json').read_bytes())
    if v==6:data.update(json.loads((HERE/'H16Child6Primes.json').read_bytes()))
    reg=PrimeRegistry(data);auth=lambda p:prime(p) or reg(p)
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,r=A.A.H,A.A.P,A.A.R;q=Q[v]
        assert auth(p) and SIG(S,h)%p==0 and auth(r) and SIG(p,2)%r==0 and auth(q) and SIG(r,v)%q==0
        assert SIG(r,v)==prod(A.F[v]) and all(auth(x) for x in A.F[v])
        assert all(auth(x) and SIG(q,e)%x==0 for e,ps in G[v].items() for x in ps)
        assert SIG(q,2)==prod(G[v][2]) and SIG(q,v)==prod(G[v][v])
        ex=((p,2),(r,v));k=[18,h,p,2,r,v];_,_,_,base,_=A.context(v,auth);es,tail=Axis.axis(h,q,ex,auth=auth);assert (es,tail)==DOM[v]
        out=[]
        for e in es if carrier is None else (carrier,):
            x=ex+((q,e),);rows=scope(h)|dict(x);o=prod(SIG(j,d) for j,d in rows.items());key=k+[q,e]
            known=set(base)|set(O.primes(3000))|{z for d,ps in G[v].items() if (e+1)%(d+1)==0 for z in ps}
            f=tuple(sorted(j for j in known if j not in rows and o%j==0));s=support(rows,f,auth);a=key,rows,f,(T,S,p),s
            if carrier is not None:
                assert e in es and not e%2
                return scan_carrier(*a,details=details)
            z=Axis.exact(h,x,f,banned=s['absent_bases']);assert z['scope']==key
            b=None;closed=z['closed'] or s['abundant']
            if not closed and {'other','exterior_named'}<=set(z.get('strict_roles',())):
                b=L.examine(*a);assert b['scope']==key;closed=b['closed_interior'] and b['closed_exterior']
            out.append(dict(scope=key,support=s,two_target=z,linear=b,closed=closed))
        return dict(scope=k,owner=str(q),axis=es,tail=tail,cuts=out,remaining=[z['scope'][-1] for z in out if not z['closed']])
    finally:Axis.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(Q));ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(a.v,carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/f'H16Child{a.v}Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
