"""Independent exact first-fiber exclusion for 11^4,3221^212 at 10^2400.

Run from repo root: python -I -S -B Research/ProofTreeV22/Fiber212.py
Only verified divisors are used; the anonymous cyclotomic cofactors are not factored.
"""
from collections import Counter
from math import gcd, lcm, prod
from pathlib import Path
from time import process_time
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Fiber214 import clr, ordinary_bank
from Frontier import open_queries
from LTESupply import _orders, _root_ladder
from LTEReserve import iroot
from Verify import _arithmetic, _prime, _seed, _vp

P=3221
FAMILIES=(
    (5,1,2,{}),
    (144983,1,2,{}),
    (843907,1,8,{2:(890551,),4:(661,1151,60605132270166881)}),
    (10378063,1,6,{2:(3,769,46685826619),4:(33151,)}),
)


def certify(B,s,a):
    if not __debug__ or not (B==10**2400 and s.exact==((11,4),(3221,212)) and not s.present and s.ban=={7,19}):
        raise ValueError('fiber-212 requires assertions and its exact pinned seed')
    start=process_time()
    assert not a.conflict
    p=P; X,D,S=a.x,a.d,a.sigma; C=B//X; H=C//D
    g=212-_vp(S,p)[0]; assert g==211
    bank=ordinary_bank(p,g,C,X,S,dict(s.exact),s.ban)
    assert 5**(p-1)>C
    ps=[p**k for k in range(4*g+1)]
    def cap(i):return (C<<bank[g-i])//ps[4*(g-i)]

    # Nonlinear Euler: each positive return must lie in a primitive lifted root
    # class. No index can be divisible by p because already 5^(p-1)>C.
    assert cap(0)<5**5
    cutoff=0
    for d in _orders(p-1)[1:]:
        if d%4==0:continue
        h=max(5,(d if d%2==0 else 2*d)-1)
        if 5**h>C:continue
        hi=iroot(C,h)
        for i,m,roots in _root_ladder(p,d,g):
            lo=min(v if v>=5 else v+4*m for v in (clr(r,m,4) for r in roots))
            if lo>hi:
                cutoff=max(cutoff,i);break
            assert lo**h>cap(i)
        else:raise AssertionError(('missing lifted cutoff',d))
    assert cutoff==95
    # Linear Euler: q >= 2*p^i-1 due to q=1 mod 4, q=-1 mod p^i.
    assert all(cap(i)<max(5,2*ps[i]-1) for i in range(124))

    # Distinct mandatory ordinary zero-return owners. They cannot be Euler by
    # the depth-124 lower bound, nor positive-return LTE bank owners.
    seen=set(s.ban)|set(dict(s.exact)); paid=ordinary=1
    assert 3**(3*p-1)>C and (p+1)**(p-1)>C
    def owner(r):
        assert _prime(r) and r not in seen and r<2*ps[124]-1
        seen.add(r)
        d=next(k for k in range(1,p) if pow(r,k,p)==1)
        assert (r**(p-1)>C if d==1 else d%2==0 or r**(d-1)>C)
    for r,c,tail,choices in FAMILIES:
        owner(r);assert _vp(D,r)[0]==c
        paid*=r**c
        lo=(c+1)//2*2
        assert tail>=lo and tail%2==0
        options=[r**tail];legal=set()
        for h in range(lo,tail,2):
            sig=(r**(h+1)-1)//(r-1)
            if any(sig%b==0 for b in s.ban):continue
            legal.add(h);children=choices[h]
            for q in children:
                owner(q);assert sig%q==0 and D%q!=0
            options.append(r**h*prod(q*q for q in children))
        assert legal==choices.keys()
        ordinary*=min(options)
    premium,rem=divmod(ordinary,paid);assert not rem
    assert (ordinary.bit_length(),paid.bit_length())==(242,63)
    assert all(cap(i)//ordinary<2*ps[i]-1 for i in range(124,131))

    # Coprime exact-order blocks: no ramified index prime divides its block.
    w=p**213
    z3=(ps[3]-1)//(p-1); z71=(ps[71]-1)//(p-1)
    z213,rem=divmod(w-1,(ps[71]-1)*z3); assert not rem
    raw={n:_vp(z,11)[1] for n,z in ((3,z3),(71,z71),(213,z213))}
    assert all(gcd(z,p*n)==1 for n,z in raw.items())
    assert all(gcd(z,y)==1 for n,z in raw.items() for k,y in raw.items() if k<n)
    assert 5*prod(raw.values())==D and not (w-1)%D
    blocks={n:z//gcd(z,paid) for n,z in raw.items() if z//gcd(z,paid)>1}
    assert prod(blocks.values())*paid==D and blocks.keys()=={71,213}

    stats=Counter(); bounded=[]
    for i in range(131,g+1):
        m=ps[i];q0=2*m-1; K=cap(i)//ordinary
        if K<q0:continue
        for n,z in blocks.items():
            t=lcm(n,4); mod=t*m;r=clr(m-1,m,t)
            low=z*pow(r,-1,mod)%mod or mod
            assert r>min(z,K) or r*low>z
        if q0<=H//premium:bounded.append(i)
    assert bounded==list(range(131,212))

    # Exterior linear implies exactly one ordinary emitter. It may be an
    # internal paid support or a truly exterior owner and may return 0 to p.
    # W=p^213 is compatible with every paid emitter (including 5).
    lifts={d:{b:(m,rr) for b,m,rr in _root_ladder(p,d,g-131)}
           for d in _orders(p-1) if d>1 and d%2 and 3**(d-1)<=C}
    scans=[]
    for i in bounded:
        m=ps[i];q0=2*m-1;j=g-i
        for b in range(j+1):
            k=j-b; pb=ps[b];Z=m*pb
            assert w%(p*Z)==0
            if b==0:
                # Do not charge named families: the emitter could be one.
                if 3*(C<<bank[k])<2*q0*q0*ps[4*k]:continue
                stats['zero test']+=1
                V=(2*q0*q0+3*H-1)//(3*H)
                assert V>1
                for n,z in (*raw.items(),(1,5)):
                    if z<V:continue
                    # The exact same upper cap H/q0 and global back-edge
                    # lower bound apply to any r^c inside this block.
                    assert D*q0*Z*min(w,q0)>=C*w*(w//Z+4)
                    stats['zero internal',n]+=1
                continue
            A=(C<<bank[k])//(q0*ps[4*k]*ordinary)
            F=(2*q0*pb+2)//3
            if A<F:continue
            V=(2*q0*q0*pb*premium+3*H-1)//(3*H)
            T=H//(q0*premium)
            assert V>1
            for n,z in blocks.items():
                if z<V:continue
                if D*premium*q0*Z*min(w,q0)>=C*w*(w//Z+4):
                    stats['global back edge',n]+=1;continue
                stats['CRT location',n]+=1
                for d,lift in lifts.items():
                    if (2*n+1)**(d-1)>A:continue
                    mod,rr=lift[b]; M=2*n*mod
                    rr=tuple(clr(r,mod,2*n) for r in rr)
                    lo=min(rr);assert lo>=2*n+1
                    h=d-1
                    while lo**h<=A:
                        for c in range(1,h+1):
                            l=max(iroot(V-1,c)+1,iroot(F-1,h)+1)
                            u=min(iroot(z,c),iroot(A,h),iroot(T,h-c) if h!=c else z)
                            if u<l:continue
                            for r in rr:
                                r0=l+(r-l)%M
                                if r0>u:continue
                                comp=z*pow(r,-c,M)%M or M
                                u2=min(u,iroot(z//comp,c))
                                if u2<r0:continue
                                # GeneralizedBackEdge's M is a nonzero multiple
                                # of Z. With t=r^(h-c), its absolute value is
                                # strictly < 3*max(1,W/q)*t/2 + W/(r-1).
                                tmax=min(T,u2**(h-c))
                                if 2*q0*Z*(r0-1)>=3*max(w,q0)*tmax*(r0-1)+2*q0*w:
                                    stats['local M']+=1;continue
                                count=1+(u2-r0)//M
                                assert count<=1000,('wide unresolved progression',i,b,n,d,h,c,count)
                                assert all(z%r1**c for r1 in range(r0,u2+1,M)),('unresolved paid support',i,b,n,d,h,c)
                                scans.append((i,b,n,d,h,c,count))
                        h+=2*d
    assert stats['local M']==533 and scans==[(152,30,213,7,6,3,1)]
    return {'nonlinear_cutoff':cutoff,'minimum_linear_return':131,
            'checks':dict(stats),'direct_scans':scans,'cpu_seconds':process_time()-start}


if __name__=='__main__':
    B,s=_seed(open_queries()['11x4.f212'].seed())
    print('PROVED 11x4.f212:',certify(B,s,_arithmetic(s)))
