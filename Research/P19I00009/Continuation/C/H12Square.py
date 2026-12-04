"""Cold exact h12 primary-square daughter axis and support-role cuts."""
from argparse import ArgumentParser
from functools import cache
from math import prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1012Small import P as PS,FACT
from Scope import PrimeRegistry,prime,SIG,S,T,O,scope,factors,init
from DoubleSupport import support
from Axis import axis,exact
import Axis,H18Linear
from H18Linear import examine
from H18Carrier import scan_carrier

H=12
P=PS[H]
Q=FACT[H][2][0]
R=5278557920477881940793835367257995583
CHAIN=[[R,794800830793181465,93741843,0,[2885127377129760884110310391630101391,82036468610892831611315767715143416]],
       [56309517196903008830315343133,-458094606161743,61624029,0,[20778356627636755479312031227,26320301677685642210831904701]],
       [913759098693522082513,-21500227355,1128521401,0,[866653549525762334703,239576717698021165015]]]
PART={1:(495939131,8827269361),2:(3,13,97,3274375339423,213127403549569,R),4:(11,641),6:(1161553,3587879,6129569140843),10:(89,141131)}
DOM=[1,2,4,5,6,8,9,10,12]


def registry():
    reg=PrimeRegistry(json.loads((HERE/'H1012Primes.json').read_bytes())); sub=PrimeRegistry({str(R):CHAIN})
    @cache
    def auth(q):return prime(q) or reg(q) or sub(q)
    assert auth(P) and SIG(S,H)%P==0 and auth(Q) and SIG(P,2)==Q
    assert all(auth(z) for z in PART[2]) and prod(PART[2])==SIG(Q,2)
    assert all(auth(z) and SIG(Q,e)%z==0 for e,w in PART.items() for z in w)
    return auth


def context(e,auth,extra=()):
    assert e in DOM and (not extra or (e==2 and len(extra)==1 and extra[0][0]==R))
    ex=((P,2),(Q,e))+tuple(extra); rows=scope(H)|dict(ex);o=prod(SIG(r,k) for r,k in rows.items())
    f=set(factors(H))|set(O.primes(3000))|{r for j,w in PART.items() if (e+1)%(j+1)==0 for r in w}
    f-=rows.keys()|{2}; f=tuple(sorted(r for r in f if o%r==0));assert all(auth(r) for r in f)
    return [18,H,*[r for a in ex for r in a]],ex,rows,f,support(rows,f,auth)


def run():
    assert __debug__
    auth=registry();old=Axis.prime,O.owner_registry; Axis.prime=auth
    try:
        es,tail=axis(H,Q,((P,2),),auth=auth); assert es==DOM and tail==26
        re,rt=axis(H,R,((P,2),(Q,2)),auth=auth); assert re==[2,4,6,8,10] and rt==21
        out=[]
        for e in es:
            key,ex,rows,f,s=context(e,auth)
            z=exact(H,ex,f,banned=s['absent_bases']); assert z['scope']==key
            out.append(dict(scope=key,support=s,cut=z))
        return dict(scope=[18,H,P,2],owner=str(Q),axis=es,tail=tail,cuts=out,
                    exact_heights_excluded=[z['scope'][-1] for z in out if z['cut']['closed']],
                    granddaughter=dict(scope=[18,H,P,2,Q,2],owner=str(R),axis=re,tail=rt))
    finally:Axis.prime,O.owner_registry=old


def linear(e,*,carrier=False,details=False):
    assert __debug__ and e in (2,4,6,8,10,12)
    auth=registry();old=H18Linear.prime,O.owner_registry; H18Linear.prime=auth; O.owner_registry=lambda:auth
    try:
        key,ex,rows,f,s=context(e,auth)
        a=key,rows,f,(T,S,Q),s
        return scan_carrier(*a,details=details) if carrier else examine(*a)
    finally:H18Linear.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--linear',type=int);ap.add_argument('--carrier',action='store_true');ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run() if a.linear is None else linear(a.linear,carrier=a.carrier,details=a.details)))
    if a.check:
        n='H12SquareReceipt.json' if a.linear is None else f'H12Square{"Carrier" if a.carrier else "Linear"}Receipt.json'
        f=json.loads((HERE/n).read_bytes()); assert z==(f if a.linear is None else next(w for w in f['fibers'] if w['scope']==z['scope']))
    print(json.dumps(z,indent=2))
