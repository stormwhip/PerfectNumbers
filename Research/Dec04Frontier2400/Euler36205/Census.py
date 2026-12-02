"""Extend the frozen ordinary-price/Hensel census to the exact 205 and 201 slices."""
from contextlib import redirect_stdout
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R=HERE.parents[1]
V=R/'ProofTreeV22'
sys.path.insert(0,str(V))
from Euler36Lower import BAN,P,B,PACKETS
sys.path.insert(0,str(R/'DualKeyBreakthrough2400/B/36'))
from HighTwo import K,get_context,price2,root,prime,prod,vp,sig,gcd
from TargetPrime import discounts
from FermatJoint import run as fermat_cap


@cache
def context(h):
    rows=((3,6),(1093,2),(P,h))
    fx,odd,X,S,D,_=get_context(rows)
    V,E=price2(rows,P)
    C=K(P,h-1,X)
    assert odd==0 and S%2==1 and vp(S,P)==1
    assert not E and V==X*P**(2*(h-1)) and C==132861
    return fx,X,S,V,C


@cache
def q17_excluded(h,a):
    _,X,S,_,_=context(h)
    assert h in (102,108) and a in (201,205)
    assert 17-1==16 and prime(17) and 35==5*7 and 69==3*23
    assert [r for r in range(1,103,2) if r%17==1]==[1,35,69]
    assert S%17==2
    bound=X*17**a*103**(16*a)
    floor={(102,201):7300,(108,201):7334,(102,205):7434,(108,205):7468}[h,a]
    assert 10**floor<=bound<10**(floor+1)
    return bound>B


@cache
def census(h,a):
    assert h in (102,108) and a in (197,201,205,209)
    fx,X,S,V,C=context(h)
    rhs=B*C*C
    cap=root(rhs//V,a-2)
    assert V*cap**(a-2)<=rhs<V*(cap+1)**(a-2)
    kinds={'scalar':[],'historical-fermat':[],'open':[]}
    for q in range(5,cap+1,4):
        if q in fx or q in BAN or gcd((q+1)//2,prod(BAN))!=1 or not prime(q):continue
        qa=q**a
        sigma=sig(q,a)
        assert sigma%4==2 and sigma%q==1
        z=sigma//2
        if gcd(z,prod(BAN))!=1 or any(vp(z,p)+vp(S,p)>e for p,e in fx.items()):continue
        if S*z%q**(a+1)==0:continue
        u=vp(z,P)
        assert 0<=u<=h-1
        if V*qa>B*P**(2*u):continue
        fixed=X*qa
        if fixed*(S*z//gcd(S*z,fixed))>B:continue
        if q==5 and a>q5_cap(h):
            kinds['historical-fermat'].append(q);continue
        if q==17 and a in (201,205) and q17_excluded(h,a):
            # Independent Fermat-prime bound, before generic pricing.
            kinds['scalar'].append(q);continue
        if S%q:
            w,U=discounts(q,a,h)
            if X*q**((w+1)*a)*U.denominator>B*U.numerator:
                kinds['scalar'].append(q);continue
        kinds['open'].append(q)
    return {'h':h,'alpha':a,'base_cap':cap,**kinds}


@cache
def q5_cap(h):
    with redirect_stdout(sys.stderr):
        cap=fermat_cap(h)
    assert cap=={102:193,108:165}[h]
    return cap


def records():
    # Authenticate the archived verifier's arithmetic source dependencies,
    # and agree with its two nearby empty control slices exactly.
    for name,digest,*_ in PACKETS:
        raw=(V/'Certificates'/name).read_bytes().replace(b'\r\n',b'\n')
        assert sha256(raw).hexdigest()==digest
        doc=json.loads(raw)
        for p,h in doc['historical_sha256'].items():
            assert sha256((R.parent/p).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h
        for row in doc['slices']:
            if row['alpha'] in (197,209):
                c=census(row['h'],row['alpha'])
                assert c['base_cap']==row['base_cap'] and not row['pairs'] and not any(c[k] for k in ('scalar','historical-fermat','open'))
    return [census(h,a) for a in (205,201) for h in (102,108)]


if __name__=='__main__':
    assert __debug__
    print(json.dumps(records(),indent=2))
