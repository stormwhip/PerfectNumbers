"""Cold exact h10 chi-four/square tertiary axes with authenticated fixed output."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10FourChild as A,Axis,H18Linear as L,Multi
from Scope import O,SIG,T,S,scope,factors,PrimeRegistry
from DoubleSupport import support
from H18Carrier import scan_carrier

R={2:2046962341,4:398330107402561091}
F={2:(7,3889,2046962341),4:(5,1291,1207681,398330107402561091)}
G={2:{2:(3,7,199526420358055363),4:(5,31,31,251,14557013941354047033858954276971)},
   4:{2:(7,7,7,19,139,175155486495569257674194677771),4:(5,101,49851835746463325606904301826461972872237379671478607374193948321281)}}
DOM={2:([1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34],69),
     4:([2,4,6,8,10,12,14,16],36)}


def context(v,e,auth):
    h,p=A.A.H,A.A.P; q=R[v];x=((p,4),(A.B,v),(q,e));rows=scope(h)|dict(x);o=prod(SIG(z,d) for z,d in rows.items())
    f=tuple(sorted(z for z in set(factors(h))|set(F[v])|{z for k,ps in G[v].items() if (e+1)%(k+1)==0 for z in ps}|set(O.primes(5000)) if z!=2 and z not in rows and o%z==0))
    return [18,h,p,4,A.B,v,q,e],x,rows,f,support(rows,f,auth)


def run(v,*,carrier=None,details=False):
    assert __debug__ and v in R
    a=A.A.registry();r=PrimeRegistry(json.loads((HERE/'H10FourTertiaryPrimes.json').read_bytes()));auth=lambda p:a(p) or r(p)
    old=Axis.prime,L.prime,Multi.prime,O.owner_registry;Axis.prime=L.prime=Multi.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p=A.A.H,A.A.P;q=R[v];assert auth(A.B) and SIG(p,4)%A.B==0
        assert SIG(A.B,v)==prod(F[v]) and all(auth(z) for z in F[v]) and all(SIG(q,e)==prod(ps) and all(auth(z) for z in ps) for e,ps in G[v].items())
        if carrier is not None:
            assert carrier in DOM[v][0] and not carrier%2
            k,_,rows,f,s=context(v,carrier,auth);return scan_carrier(k,rows,f,(T,S,p),s,details=details)
        x=((p,4),(A.B,v));es,tail=Axis.axis(h,q,x,auth=auth);assert (es,tail)==DOM[v]
        out=[]
        for e in es:
            k,y,rows,f,s=context(v,e,auth); z=Axis.exact(h,y,f,banned=s['absent_bases']);assert z['scope']==k
            b=m=None;closed=z['closed'] or s['abundant']
            if not closed:
                roles=set(z.get('strict_roles',()))
                # A mandatory Euler comparator can stay open (not an error or cut).
                if not closed and not e%2 and {'other','exterior_named'}<=roles:
                    b=L.examine(k,rows,f,(T,S,p),s);assert b['scope']==k
                    closed=b['closed_interior'] and b['closed_exterior']
            out.append(dict(scope=k,support=s,two_target=z,three_target=m,linear=b,closed=closed))
        return dict(scope=[18,h,p,4,A.B,v],owner=q,axis=es,tail=tail,cuts=out,remaining=[z['scope'][-1] for z in out if not z['closed']])
    finally:Axis.prime,L.prime,Multi.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(R));ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(a.v,carrier=a.carrier,details=a.details)))
    if a.check:assert z==json.loads((HERE/f'H10FourTertiary{a.v}Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
