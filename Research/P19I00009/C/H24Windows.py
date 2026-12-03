"""Post-factor h24 exact interior and exterior Euler window bounds; no candidate scan."""
from fractions import Fraction
from math import gcd,isqrt,prod
from pathlib import Path
import json
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
from H24Factors import authenticate,S,T,R,O
from Linear import ratio_data, strip, losses


def run():
    factors,reg=authenticate(); inherited=O.owner_registry(); rows={19:30,T:18,S:24}
    try:
        O.owner_registry=lambda:lambda n: inherited(n) or reg(n)
        X,D,ext,g,k,owners,special,data=ratio_data(rows,factors)
    finally:O.owner_registry=inherited
    Z=strip(R.C.sigma(T,18),rows.keys()|owners.keys())
    assert Z>1 and Z%19 and Z==strip(D,owners)
    E=prod(min(x[1] for x in table) for table in data.values())
    B=R.B; bank,nl,_,_=losses(T,S,g,k,B//X,tuple(set(rows)|set(owners)),False)
    raw=Fraction(X*T**(2*g)*S**(2*k)*prod(owners.values()),bank)
    assert raw/max([1,nl,*[owners[r]/x for r,x in special.items()]])>B
    n,d=raw.numerator,raw.denominator
    Ms=[T**i for i in range(g+1)]; Ss=[S**u for u in range(k+1)]
    # Retain all of Z when the anonymous emitter does not divide it.
    base=B//(X*(D//Z)*E); outside={19:base,0:base//Z}
    prior=json.loads((C/'H24PriceReceipt.json').read_bytes())
    assert prior['cell']==[18,24] and prior['exterior_named_floor']>=2401
    interior=[]; exterior=[]; source={0:0,19:0}
    for j in range(g+1):
        for v in range(k+1):
            M=Ms[j]*Ss[v]; q0=max(3,2*M-1); num=B*M*M*d
            qhi=num//n
            assert gcd(M,38)==1
            h=min(qhi,Z)
            if h>=q0:
                qm=76*M; qa=(-1)%M; qa+=M*((1-qa)*pow(M,-1,76)%76)
                cm=38*M; ca=(-Z)%M; ca+=M*((1-ca)*pow(M,-1,38)%38)
                first=q0+(qa-q0)%qm; cl=(Z+h-1)//h; cf=cl+(ca-cl)%cm
                nq=max(0,(h-first)//qm+1); nc=max(0,(Z//q0-cf)//cm+1)
                if nq and nc:interior.append([j,v,str(min(nq,nc))])
            a=(q0+2*M)//(2*M);a+=a%2==0
            while gcd(a,T*S)>1:a+=2
            q0=2*M*a-1
            solo=min(qhi,ext//E)
            if solo<q0:continue
            possible={i:0 for i in outside}
            hmin_num=2*q0*q0*n; hden=3*num
            for i in range(g-j+1):
                for u in range(k-v+1):
                    H=Ms[i]*Ss[u]
                    if H*hden<hmin_num:continue
                    if 2*q0*q0*H>=3*base:break
                    raw_hi=isqrt((hden*H)//(2*n))
                    for s,budget in outside.items():
                        if 2*q0*q0*H>=3*budget:continue
                        possible[s]=max(possible[s],min(solo,raw_hi,isqrt((3*budget-1)//(2*H))))
            def bound(q):
                b=(q+1)//(2*M);b-=b%2==0
                while b>=a and gcd(b,T*S)>1:b-=2
                return b
            bs={s:bound(q) for s,q in possible.items()}; high=max(bs.values())
            if high>=a:
                tags=[s for s,b in bs.items() if b>=a]
                exterior.append([j,v,str(a),str(high),tags])
                for s in tags:source[s]+=1
    return dict(cell=[18,24],interior=interior,exterior=exterior, source_counts=source)

if __name__=='__main__':
    assert __debug__
    z=run()
    if '--check' in sys.argv:assert json.loads(json.dumps(z))==json.loads((C/'H24WindowsReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
