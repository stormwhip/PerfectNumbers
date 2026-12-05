"""Cold h10 primary-square compulsory daughter axis, with exact high role cuts."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10Euler as A,Axis,H18Linear
from Scope import O,scope,SIG,factors,T,S,PrimeRegistry
from DoubleSupport import support

Q=1788486054214056731745509051356189
D=610798301996940795589691625092483347
E=1745629370426871611394593927071
CHAINS={str(E):[[E,-2302318799030297,28422950122051,0,[1446037997974179043073627913758,379070537425533661122901744000]]],
        str(D):[[D,-1562983681178314595,251736049,0,[480885766295175571590979758184751087,99338814019767766886964092897868087]],
                [2426344198311227158223474407,-5519440235641,5169927,0,[1791439095879167417681207279,554064142735615974207817395]],
                [469318850790588083287,-13970592191,2101723,0,[323432141251597925263,67108385066730622259]]]}
PART={1:(5,7,37,41,113),2:(3,E,D),4:(11,101,211),6:(29,449,10753,1139940956499997),10:(23,89,63140302919),12:(157,)}


def registry():
    a=A.registry();c=PrimeRegistry(CHAINS);auth=lambda p:a(p) or c(p)
    assert auth(Q) and SIG(A.P,2)==prod(A.FACT[A.H][2]) and Q in A.FACT[A.H][2]
    assert all(auth(p) for p in A.FACT[A.H][2]) and SIG(Q,2)==prod(PART[2])
    assert all(auth(p) and SIG(Q,j)%p==0 for j,ps in PART.items() for p in ps)
    return auth


def context(e,auth,extra=()):
    p,h=A.P,A.H; ex=((p,2),(Q,e))+tuple(extra);rows=scope(h)|dict(ex);o=prod(SIG(r,k) for r,k in rows.items())
    f=tuple(sorted(r for r in set(factors(h))|set(A.FACT[h][2])|{r for j,w in PART.items() if (e+1)%(j+1)==0 for r in w}|set(O.primes(9000)) if r!=2 and r not in rows and o%r==0));assert all(auth(r) for r in f)
    return [18,h,*[v for q in ex for v in q]],ex,rows,f,support(rows,f,auth)


def run():
    assert __debug__
    auth=registry();old=Axis.prime,H18Linear.prime,O.owner_registry
    Axis.prime=H18Linear.prime=auth
    try:
        p,h=A.P,A.H;es,tt=Axis.axis(h,Q,((p,2),),auth=auth);assert es==[1,2,4,5,6,8,9,10,12] and tt==25
        w=[]
        for e in es:
            key,ex,rows,f,s=context(e,auth);z=Axis.exact(h,ex,f,banned=s['absent_bases']); assert z['scope']==key
            a=H18Linear.examine(key,rows,f,(T,S,Q),s) if e in (8,10) else None
            if a is not None:assert {'other','exterior_named'}<=set(z['strict_roles']) and a['scope']==key and a['closed_interior'] and a['closed_exterior']
            w.append(dict(scope=key,support=s,two_target=z,linear=a,closed=z['closed'] or a is not None))
        left=[r['scope'][-1] for r in w if not r['closed']];assert left==[2,4,6,12]
        return dict(scope=[18,h,p,2],owner=str(Q),axis=es,tail=tt,cuts=w,remaining=left)
    finally:Axis.prime,H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10SquareReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
