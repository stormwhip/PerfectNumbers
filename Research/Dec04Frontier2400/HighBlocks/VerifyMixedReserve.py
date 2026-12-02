"""Verify a disjoint conditional 1/7 reserve for low-return internal square rows."""
from collections import Counter
from functools import cache
from math import gcd, isqrt
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from CompareReserve import A,B,C,P,R,S,X,crt,lifted,iroot
from VerifyJoint import sigma_valuation

D=A*C
MASS=10**54
BLOCKS=((A,269),(C,103))


@cache
def cubic_rows():
    rows=[]
    for a in range(269):
        p=P**a
        if p>MASS:
            break
        for b in range(102):
            s=S**b
            m=p*s
            if m>MASS:
                break
            if m==1:
                continue
            for u in lifted(P,3,a) if a else (0,):
                for v in lifted(S,3,b) if b else (0,):
                    rows.append((m,crt(u,p,v,s)))
    return rows


def verify_squares():
    stats=Counter()
    for m,u in cubic_rows():
        for c in (1,2):
            E,G=20*(14-c),273  # 20*(2-c/7) on lhs and 39 on rhs, both scaled by 7
            d=gcd(E,G); E//=d; G//=d
            E8,G8=20*(16-c),312
            d=gcd(E8,G8); E8//=d; G8//=d
            upper=iroot(m**G-1,E)
            inherit=iroot(m**G8-1,E8)
            for Z,ell in BLOCKS:
                M=2*ell*m
                r=crt(1,2*ell,u,m)
                lo=R+(r-R)%M
                hi=min(iroot(Z//R,c),upper)
                # Inherit the published 1/8 row inequality itself, not the
                # outward extension of its search window or any search output.
                lo+=M*max(0,(inherit-lo)//M+1)
                if lo>hi:
                    continue
                z=Z*pow(r,-c,M)%M
                k0=max(R,-(-Z//hi**c));k1=Z//lo**c
                k0+=(z-k0)%M
                n=(hi-lo)//M+1; nk=max(0,(k1-k0)//M+1)
                stats['intervals']+=1
                stats['divisions']+=min(n,nk)
                stats['max_shorter']=max(stats['max_shorter'],min(n,nk))
                if n<=nk:
                    assert all(Z%r0**c for r0 in range(lo,hi+1,M))
                else:
                    for k in range(k0,k1+1,M):
                        if Z%k:
                            continue
                        r0=iroot(Z//k,c)
                        assert r0**c*k!=Z or not lo<=r0<=hi or r0%M!=r
    return dict(stats)


def verify_high_inequalities():
    # For r>=R, F(r)<2r². Nielsen at 31 gives <=31² r for order 5/15.
    # Each row category uses m <= K*r^e and h>=hmin. Verify r^(120h)>=(K*r^e)^273.
    categories=((31,0,4),(2*31,2,8),(31**2,1,4),(2*31**2,3,14))
    for K,e,h in categories:
        assert 120*h>273*e and R**(120*h-273*e)>K**273
    assert X*R**149<=B<X*R**150
    assert 150<min(P**2,S,5*P)
    assert max(A,C)<10**1000
    assert (P-1,S-1)==(30,3228)
    assert [d for d in range(1,151,2) if 30%d==0]==[1,3,5,15]
    assert [d for d in range(1,151,2) if 3228%d==0]==[1,3]
    assert (31,3229)==(P,S) and gcd(X,D)==1


def verify_fifth_application():
    sys.path.insert(0,str(HERE.parents[1]/'DualKeyBreakthrough2400'/'Theory'))
    from ReserveGrid import improved, getk
    loss=(getk(improved(),268,101)+15)//16
    assert loss==237
    q0=10**8+1
    Y=P**268*S**101
    def test(f,Q,i,j,exterior):
        E=20*f
        d=5*E if exterior else 5*(E-20)
        return X**E*D**20*(Y//(P**i*S**j))**(39*f)*Q**d*10**(42*E)>B**E*2**(loss*f)
    classes=((1,0),(2,0),(0,1))
    for q in (138902479,104638903,14716545665249,325315045204823183):
        assert q>10**8 and gcd(q,D*X)==1
        assert q%4!=1 or gcd(q+1,P*S)>1 or tuple(sigma_valuation(t,q,5) for t in (P,S)) not in classes
    thresholds=(118,281,339)
    for (i,j),k in zip(classes,thresholds,strict=True):
        assert test(7,q0,i,j,True) and test(7,R,i,j,False)
        # G is the product of prepaid powers of good *ordinary* owners only.
        plain=X**280*D**35*(Y//(P**i*S**j))**546*10**11760
        rhs=B**280*2**(14*loss)
        ext=plain*q0**1400
        assert ext*10**(5*(k-1))<=rhs<ext*10**(5*k)
        # For an internal Euler row, use the weaker old 1/8 refund, not 1/7.
        assert plain*R**1225>rhs
    for q,ij in ((100002337,(1,0)),(100012753,(2,0))):
        assert q>=q0 and q<R and q%4==1 and gcd(q*(q+1),P*S*7*11*19)==1
        assert gcd((q**6-1)//(q-1),7*11*19)==1
        assert all(q%d for d in range(3,isqrt(q)+1,2))
        assert tuple(sigma_valuation(t,q,5) for t in (P,S))==ij
        assert not test(8,q,*ij,True) and test(7,q,*ij,True)
    print('PASS disjoint fifth-origin comparison: true returns', classes,
          'exterior good-support exponents', thresholds, 'internal already excluded by 1/8', flush=True)


def main():
    if not __debug__:
        raise SystemExit('assertions needed')
    verify_high_inequalities()
    receipt=verify_squares()
    assert receipt==dict(intervals=2591,divisions=20_431_926,max_shorter=120_102)
    print('PASS mixed ordinary reserve square windows',receipt,flush=True)
    verify_fifth_application()


if __name__=='__main__':
    main()
