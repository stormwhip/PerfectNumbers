"""Exact bounded cofactor checks for h18's named exterior emitter alternative."""
from fractions import Fraction
from math import gcd, prod
from pathlib import Path
import json
import sys
C=Path(__file__).resolve().parent
sys.path[:0]=[str(C.parent/'D'),str(C.parent)]
from H14F18 import O,R,S,T,PrimeRegistry,run as auth
from Linear import ratio_data,strip,losses


RO=14863990260970928454597793518456513408240824053498335813959323819651
PEEL=(3,3067,6277,277863066643770241)
REST=13767428837431400603416282999214374174988432488419664042718654313932411236492448457621901774865015486116132729


def run(limit=100000):
    assert __debug__ and limit in (100000,100000000)
    assert prod(PEEL)*REST==R.C.sigma(RO,2)
    fixed={19:30,T:18,S:18}
    a=auth(True,18)
    hints=tuple(r for r in a['secondary_factors'] if r not in fixed)
    certs=PrimeRegistry(json.loads((C.parent/'H18F18Registry.json').read_bytes()))
    inherited=O.owner_registry()
    try:
        O.owner_registry=lambda:lambda r: inherited(r) or r in certs.subjects
        X,D,ext,g,k,ordinary,_,rows=ratio_data(fixed,hints)
    finally:O.owner_registry=inherited
    B=R.B
    loss=losses(T,S,g,k,B//X,tuple(set(fixed)|set(ordinary)),False)[0]
    raw=Fraction(X*T**(2*g)*S**(2*k)*prod(ordinary.values()),loss)
    minimum={r:min(extra for u,extra,C,z in data) for r,data in rows.items()}
    rest=prod(minimum.values())
    Z=strip(D,ordinary)
    # All anonymous bases are ordinary and distinct from q or named emitter.
    from math import isqrt
    parity=1 if isqrt(Z)**2==Z else next((a for a in range(3,10001,2) if R.C.valuation(Z,a)%2),10001)
    n,d=raw.numerator,raw.denominator
    baseline=set(); new=set(); unsettled=[]; tested=passes=potential=0
    for j in range(g+1):
        for v in range(k+1):
            M=T**j*S**v; q0=max(3,2*M-1)
            num=B*M*M*d
            if q0*n>num:continue
            for r, data in rows.items():
                other=rest//minimum[r]
                if q0*other*minimum[r]>ext:continue
                rc=ordinary[r]
                for (i,u),extra,Zr,z in data:
                    if i+j>g or u+v>k:continue
                    upper=min(num//n,ext//(other*extra),
                              (num*rc.numerator*z.denominator)//(n*rc.denominator*z.numerator))
                    if upper<q0 or q0*((-Zr)%M or M)>Zr:continue
                    baseline.add((j,v))
                    # This exact product need not authenticate REST as prime.
                    # q exceeds each small factor at the matched long paths,
                    # so it must divide the remaining cofactor.
                    if r==RO and extra==RO and q0>max(PEEL):
                        Zr=gcd(Zr,REST)
                    upper=min(upper,ext//(other*extra*parity),Zr)
                    if upper<q0:continue
                    L=4*M; qa=2*M-1
                    first=q0+(qa-q0)%L
                    nq=max(0,(upper-first)//L+1)
                    ca=(-Zr)%M
                    lo=(Zr+upper-1)//upper; hi=Zr//q0
                    # Zr and q odd, so their positive cofactor is odd too.
                    cf=lo+(ca-lo)%M
                    cf+=(cf%2==0)*M
                    nc=max(0,(hi-cf)//(2*M)+1)
                    if not nq or not nc:continue
                    count=min(nq,nc);potential+=1
                    if count>limit:
                        new.add((j,v));unsettled.append([j,v,str(r),str(extra),str(count)]);continue
                    tested+=count
                    qs=range(first,upper+1,L) if nq<=nc else (Zr//c for c in range(cf,hi+1,2*M) if Zr%c==0)
                    for q in qs:
                        if not q0<=q<=upper or q%L!=qa or Zr%q:continue
                        if R.C.valuation((q+1)//2,T)!=j or R.C.valuation((q+1)//2,S)!=v:continue
                        if any(pow(a,q-1,q)!=1 for a in (2,3,5,7,11,13,17,19,23)):continue
                        passes+=1;new.add((j,v));unsettled.append([j,v,str(r),str(extra),str(q)])
    return dict(cell=[18,18],prefilter=len(baseline),parity=parity, tested=tested,paths=potential,
                fermat_passes=passes,remaining=[list(x) for x in sorted(new)],unsettled=unsettled)

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    full='--full' in sys.argv
    z=run(100000000 if full else 100000)
    if '--check' in sys.argv:
        receipt='H18NamedFullReceipt.json' if full else 'H18NamedReceipt.json'
        assert z==json.loads((C/receipt).read_bytes())
    print(json.dumps(z,indent=2))
