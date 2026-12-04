"""Bounded h28 exterior Euler projection and short-window emitter tests."""
from fractions import Fraction
from math import gcd,isqrt,prod
from pathlib import Path
import json
import sys
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
from H28Price import F,O,R,PrimeRegistry
from Linear import ratio_data,strip,losses
from PairedPrice import root


def run(*, sharpen=False, reciprocal=False):
    assert __debug__
    T,S=R.T,R.SECOND[18]; rows={19:30,T:18,S:28}; B=R.B
    reg=PrimeRegistry(json.loads((C/'H28Registry.json').read_bytes())); inherited=O.owner_registry()
    assert all(reg(r) for r in F) and prod(F)==R.C.sigma(S,28) and R.C.sigma(19,30)==T
    try:
        O.owner_registry=lambda:lambda p: inherited(p) or p in reg.subjects
        X,D,ext,g,k,owners,special,columns=ratio_data(rows,F)
    finally:O.owner_registry=inherited
    E=prod(min(x[1] for x in table) for table in columns.values())
    Z=strip(D,owners)
    assert Z>1 and Z%19 and R.C.sigma(T,18)%Z==0
    rough=10_000_001
    if reciprocal:assert sharpen and all(Z%c for c in range(39,rough,38))
    parity=1 if isqrt(Z)**2==Z else next((a for a in range(3,10001,2) if R.C.valuation(Z,a)%2),10001)
    loss,nl,_,_=losses(T,S,g,k,B//X,tuple(set(rows)|set(owners)),False)
    raw=Fraction(X*T**(2*g)*S**(2*k)*prod(owners.values()),loss)
    assert raw/max([1,nl,*[owners[r]/v for r,v in special.items()]])>B
    prior=json.loads((C/'H28PriceReceipt.json').read_bytes())
    assert prior['cell']==[18,28] and prior['role_floors'][2]>=2401
    n,s=raw.numerator,raw.denominator
    unbooked=B//(X*(D//Z)*E); budget={0:unbooked//(Z*parity),19:unbooked}
    tp=[T**j for j in range(g+1)]; sp=[S**v for v in range(k+1)]
    base=[]; dead=[]; survivors=[]; scanned=[]
    for j,Mj in enumerate(tp):
        for v,Mv in enumerate(sp):
            M=Mj*Mv; num=B*M*M*s
            a=1 if M>1 else 3
            while gcd(a,T*S)>1:a+=2
            q0=2*M*a-1
            solo=min(ext//E,num//n)
            if solo<q0:continue
            base.append([j,v]); U={0:0,19:0}; hnum=2*q0*q0*n; hden=3*num
            for i in range(g-j+1):
                for u in range(k-v+1):
                    H=tp[i]*sp[u]
                    if H*hden<hnum:continue
                    if 2*q0*q0*H>=3*unbooked:break
                    hi=isqrt((hden*H)//(2*n))
                    for knd,t in budget.items():
                        if 2*q0*q0*H<3*t:
                            U[knd]=max(U[knd],min(solo,hi,isqrt((3*t-1)//(2*H))))
            endpoints={}
            for knd,hi in U.items():
                b=(hi+1)//(2*M);b-=b%2==0
                while b>=a and gcd(b,T*S)>1:b-=2
                if b>=a:endpoints[knd]=b
            if not endpoints:
                dead.append([j,v]);continue
            b=max(endpoints.values()); tests=fermat=orders=0; unresolved=False
            if b-a<= (10_000 if sharpen else 512):
                for m in range(a,b+1,2):
                    if gcd(m,T*S)>1:continue
                    q=2*M*m-1
                    if gcd(D,q)>1:continue
                    tests+=1
                    if any(c<q and pow(c,q-1,q)!=1 for c in (2,3,5,7,11,13,17,19,23)):continue
                    fermat+=1
                    if 0 in endpoints and m<=endpoints[0]:unresolved=True;continue
                    H=None
                    if sharpen and (j,v)==(5,18):
                        pmax=min(3000,q-1)
                        if any(q%c==0 for c in range(3,pmax+1,2)):continue
                        H=[tp[i]*sp[u] for i in range(g-j+1) for u in range(k-v+1)
                           if 2*q*q*n<=hden*tp[i]*sp[u] and 2*q*q*tp[i]*sp[u]<3*unbooked]
                        if not H:continue
                    wcap=unbooked//q
                    if q<=wcap.bit_length()+2:unresolved=True;continue
                    for d in range(3,wcap.bit_length()+2,2):
                        if 3**(d-1)>wcap:break
                        if (q-1)%d:continue
                        orders+=1; ds=[c for c in range(1,d) if d%c==0]
                        gen=next((z for c in range(2,512) if pow(z:=pow(c,(q-1)//d,q),d,q)==1 and all(pow(z,t,q)!=1 for t in ds)),None)
                        if gen is None or gcd(q,38)>1:unresolved=True;continue
                        hi=root(wcap,d-1); inv=pow(q,-1,38)
                        for i in range(1,d):
                            if gcd(i,d)>1:continue
                            x=pow(gen,i,q); r=x+q*((1-x)*inv%38)
                            if r<3:r+=38*q
                            mod=38*q
                            lo=3
                            if reciprocal and (j,v) in ((5,18),(6,10)):
                                lo=rough
                            r=lo+(r-lo)%mod
                            cnt=max(0,(hi-r)//mod+1)
                            direct=True
                            if reciprocal and (j,v) in ((5,18),(6,10)) and cnt:
                                assert gcd(r,mod)==1
                                ca=(Z+hi-1)//hi; cb=Z//lo
                                x=Z*pow(r,-1,mod)%mod
                                cr=ca+(x-ca)%mod; nc=max(0,(cb-cr)//mod+1)
                                if nc<cnt:r,cnt,direct=cr,nc,False
                            if cnt>512:
                                unresolved=True;continue
                            for zz in range(r,r+cnt*mod,mod):
                                if Z%zz:continue
                                z=zz if direct else Z//zz
                                if Z%z:continue
                                if H is None:unresolved=True;continue
                                alpha=R.C.valuation(Z,z)
                                for e in range(d-1,wcap.bit_length()+1,d):
                                    if z**e>wcap:break
                                    if e%2 or e<alpha:continue
                                    # Pay all of D, replacing just the exponent above v_z(D).
                                    if X*D*E*q*z**(e-alpha)>B:continue
                                    sig=R.C.sigma(z,e)
                                    if sig%q:continue
                                    h=T**R.C.valuation(sig,T)*S**R.C.valuation(sig,S)
                                    if h in H:unresolved=True
                scanned.append([j,v,(b-a)//2+1,tests,fermat,orders,unresolved])
                if not unresolved:continue
            survivors.append([j,v,str(a),str(b),sorted(endpoints)])
    return dict(cell=[18,28],solo=len(base),projection_excluded=dead,scanned=scanned, residual=survivors)

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    sharpen='--sharpen' in sys.argv
    reciprocal='--reciprocal' in sys.argv
    z=run(sharpen=sharpen or reciprocal,reciprocal=reciprocal)
    if '--check' in sys.argv:
        receipt='H28ExteriorReciprocalReceipt.json' if reciprocal else ('H28ExteriorSharpenReceipt.json' if sharpen else 'H28ExteriorReceipt.json')
        assert z==json.loads((C/receipt).read_bytes())
    print(json.dumps(z,indent=2))
