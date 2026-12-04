"""Anonymous interior linear Euler only: exact f18.h28 cyclotomic windows."""
from fractions import Fraction
from math import gcd,prod
from pathlib import Path
import json
import sys
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
from H28Price import F,O,R,PrimeRegistry
from Linear import ratio_data,strip,losses


def run():
    assert __debug__
    T,S=R.T,R.SECOND[18]; fixed={19:30,T:18,S:28}; B=R.B
    reg=PrimeRegistry(json.loads((C/'H28Registry.json').read_bytes()))
    assert all(reg(r) for r in F) and prod(F)==R.C.sigma(S,28) and R.C.sigma(19,30)==T
    base=O.owner_registry()
    try:
        O.owner_registry=lambda:lambda r:base(r) or r in reg.subjects
        X,D,_,g,k,owners,special,_=ratio_data(fixed,F)
    finally:O.owner_registry=base
    Z=strip(D,owners)
    assert Z>1 and Z%19 and gcd(Z,T*S)==1 and R.C.sigma(T,18)%Z==0
    bank,nl,_,_=losses(T,S,g,k,B//X,tuple(set(fixed)|set(owners)),False)
    raw=Fraction(X*T**(2*g)*S**(2*k)*prod(owners.values()),bank)
    assert raw/max([1,nl,*[owners[r]/z for r,z in special.items()]])>B
    before=set(); after=[]; tests=passes=0; long=[]
    for j in range(g+1):
        for v in range(k+1):
            M=T**j*S**v; a=max(3,2*M-1); b=min(Z,int(B*M*M/raw))
            if a>b or a*((-Z)%M or M)>Z:continue
            before.add((j,v))
            assert gcd(76,M)==1
            qmod=76*M; qx=(-1)%M; qx+=M*((1-qx)*pow(M,-1,76)%76)
            cmod=38*M; cx=(-Z)%M; cx+=M*((1-cx)*pow(M,-1,38)%38)
            qfirst=a+(qx-a)%qmod; nq=max(0,(b-qfirst)//qmod+1)
            cl=(Z+b-1)//b; ch=Z//a; cf=cl+(cx-cl)%cmod; nc=max(0,(ch-cf)//cmod+1)
            n=min(nq,nc)
            if not n:continue
            if n>100000:
                after.append((j,v));long.append([j,v,str(a),str(b),str(n)]);continue
            tests+=n
            qs=range(qfirst,b+1,qmod) if nq<=nc else (Z//c for c in range(cf,ch+1,cmod) if Z%c==0)
            for q in qs:
                if not a<=q<=b or q%qmod!=qx or Z%q:continue
                if R.C.valuation((q+1)//2,T)!=j or R.C.valuation((q+1)//2,S)!=v:continue
                if pow(2,q-1,q)!=1:continue
                passes+=1;after.append((j,v))
    after=set(after)
    return dict(cell=[18,28],before=len(before),remaining=len(after),tested=tests,fermat_passes=passes,
                excluded=[list(x) for x in sorted(before-after)],residual=[list(x) for x in sorted(after)],long=long)

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    z=run()
    if '--check' in sys.argv:assert z==json.loads((C/'H28InteriorReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
