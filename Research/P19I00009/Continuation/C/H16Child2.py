"""Cold h16 child-two exact 38011 axis reductions (not whole h16)."""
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

Q=38011
F={2:(3,19,31,619,1321),4:(5,417521267531399221),6:(7,239,71083170803,25363224396343),8:(37,2161,7219,51481),
   10:(67,89,1989989),12:(53,443,387474719725939187928882363652261261020487291070767),
   28:(59,233,215587,13705313108266919,2469350821443235009993,13065661640431275663106507),
   30:(411590991543765750290321960484628259,),36:(149,1259,5358320013014401),40:(599003789010717403,),
   42:(173,947,8447766397564471,538871999563685707),46:(1693,6377807,556296203399,40099499317193),
   52:(2011033,14354839,15037283530632956339118189774854273),58:(709,204947058686123251,301902075039920237737),
   60:(17236771,320332320646003113709033),66:(1877,107603,8005869397,18029342623),
   70:(283234621,1037563112631128453,6046717183720411637,571709532315801578270157343),72:(44531,484867)}


def run(*,carrier=None,interior=None,details=False,subset=(),extras=None,extra_primes=None):
    assert __debug__
    d=json.loads((HERE/'H16Child2Primes.json').read_bytes());d.update(extra_primes or {});reg=PrimeRegistry(d);auth=lambda p:prime(p) or reg(p)
    fs=dict(F);fs.update(extras or {})
    old=Axis.prime,L.prime,O.owner_registry;Axis.prime=L.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,r=A.A.H,A.A.P,A.A.R;x=((p,2),(r,2));k=[18,h,p,2,r,2]
        assert auth(p) and SIG(S,h)%p==0 and auth(r) and SIG(p,2)%r==0 and auth(Q) and SIG(r,2)%Q==0
        assert SIG(r,2)==prod(A.F[2]) and all(auth(q) for q in A.F[2]);assert all(auth(q) and SIG(Q,e)%q==0 for e,ps in fs.items() for q in ps)
        assert all(prod(ps)==SIG(Q,e) for e,ps in (extras or {}).items())
        _,_,_,base,_=A.context(2,auth);es,tail=Axis.axis(h,Q,x,auth=auth);assert es==list(range(2,75,2)) and tail==152
        assert carrier is None or interior is None
        selected=carrier if carrier is not None else interior
        out=[]
        for e in ((selected,) if selected is not None else subset or es):
            assert e in es
            z=x+((Q,e),);rows=scope(h)|dict(z);o=prod(SIG(q,j) for q,j in rows.items());key=k+[Q,e];known=set(base)|set(O.primes(3000))|{q for d,ps in fs.items() if (e+1)%(d+1)==0 for q in ps}
            f=tuple(sorted(q for q in known if q not in rows and o%q==0));s=support(rows,f,auth);a=key,rows,f,(T,S,p),s
            if carrier is not None:return scan_carrier(*a,details=details)
            if interior is not None:
                from H16PostTen import interior as boxes
                return dict(scope=key,boxes=boxes(rows,f,s,(T,S,p)))
            v=Axis.exact(h,z,f,banned=s['absent_bases']);assert v['scope']==key
            b=None;closed=v['closed'] or s['abundant']
            if not closed and {'other','exterior_named'}<=set(v.get('strict_roles',())):
                b=L.examine(*a);assert b['scope']==key;closed=b['closed_interior'] and b['closed_exterior']
            out.append(dict(scope=key,support=s,two_target=v,linear=b,closed=closed))
        done=[z['scope'][-1] for z in out if z['closed']]
        return dict(scope=k,owner=str(Q),axis=es,tail=tail,cuts=out,exact_heights_excluded=done,remaining=sorted(set(es)-set(done)))
    finally:Axis.prime,L.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,nargs='*');ap.add_argument('--carrier',type=int);ap.add_argument('--details',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run(carrier=a.carrier,details=a.details,subset=tuple(a.e))))
    if a.check:assert z==json.loads((HERE/'H16Child2Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
