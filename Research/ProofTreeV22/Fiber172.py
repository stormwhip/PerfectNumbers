"""Complete pinned 13x4.f172 contradiction via Fiber214's emitter cap.

Run python -I -S -B Research/ProofTreeV22/Fiber172.py from this checkout.
The certificate uses no factorization of the residual 769-digit block.
"""
from pathlib import Path
import sys
from math import gcd, prod, isqrt
from time import process_time
from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Fiber214 import ordinary_bank, clr, _root_ladder, _orders
from LTEReserve import iroot as rt
from Verify import _seed, _arithmetic, _vp, _prime, _block_partition, _split_completion
from Frontier import open_queries

def certify(B,state,a):
    if not __debug__ or not (B==10**2400 and state.exact==((13,4),(30941,172)) and not state.present
                             and state.ban=={7,11,19,31}):
        raise ValueError('fiber-172 requires assertions and its exact pinned seed')
    started=process_time()
    assert not a.conflict
    p=30941
    X,S,D=a.x,a.sigma,a.d; C=B//X; H=C//D; U=X//gcd(X,S)
    g=172-_vp(S,p)[0]
    assert g==171 and _prime(173) and (p-1)==4*7735
    assert 3**(p-1)>C
    f=ordinary_bank(p,g,C,X,S,dict(state.exact),state.ban)
    assert f==[0]*9+[5]*(g-8)
    def cap(i):return (C<<f[g-i])//p**(4*(g-i))
    raw=(p**173-1)//(p-1)
    assert D==_vp(raw,13)[1]
    named=tuple(r for r in (3,5,17,61,3461) if D%r==0)
    cut={}
    assert 5**(p-1)>C
    for d in _orders(p-1)[1:]:
        if d%4==0:continue
        h=max(5,(d if d%2==0 else 2*d)-1)
        if 5**h>C:continue
        hi=rt(C,h)
        for depth,m,rr in _root_ladder(p,d,g):
            if min(r if r>=5 else r+4*m for r in (clr(r,m,4) for r in rr))>hi:
                cut[d]=depth;break
        else: raise AssertionError(d)
    lo=max(cut.values()); first=next(i for i in range(g+1) if cap(i)>=max(5,2*p**i-1))
    assert all(cap(i)==0 for i in range(lo))
    internal=[]; outside=[]
    P=_split_completion(_block_partition(state,a),list(named),200000)
    for i in range(first,g+1):
        m=p**i; Q=2*m-1; r=clr(m-1,m,692); M=692*m
        assert Q>173 and D%173
        comp=D*pow(r,-1,M)%M or M
        if r<=cap(i) and r*comp<=D:internal.append((i,(min(D//comp,cap(i))-r)//M+1,(D//r-comp)//M+1))
        upper=min(cap(i),H//P,H//(m//gcd(m,U)), (isqrt(1+8*H*U)-1)//2)
        count=max(0,(upper-Q)//(4*m)+1)
        if count:outside.append((i,count))
    assert first==108 and lo==73 and not internal
    # Ordinary 3461 has zero p-return (its order modulo p is even).
    # On each low branch charge only proved distinct zero-return inputs.
    parent=3461
    large=(705735121725402100245775369307552936639,30532799243982093114379829077942067,14405565612307563554741,13526098676369987)
    assert _prime(large[-1])
    for n,l in zip(large,large[1:]):
        assert (n-1)%l==0 and l*l>n
        assert any(pow(z,n-1,n)==1 and gcd(pow(z,(n-1)//l,n)-1,n)==1 for z in range(2,40))
    branches={2:{619:6,1489:6},4:{5:6,241:2,119109074681:6},6:{127:2,3479897:2,90468320951:2},8:{619:6,1489:6},10:{8273:2,42923:2,81876323:2,8484574554222066983:2},12:{53:6,large[0]:2}}
    assert _prime(parent) and parent<2*p**first-1 and pow(parent,7735,p)!=1
    assert _vp(D,parent)[0]==1
    opts=[parent**16]
    for h in range(2,16,2):
        sig=(parent**(h+1)-1)//(parent-1)
        if any(sig%z==0 for z in state.ban):
            assert h not in branches
            continue
        for r,low in branches[h].items():
            assert (r==large[0] or _prime(r)) and r<2*p**first-1 and pow(r,7735,p)!=1
            assert D%r and r not in dict(state.exact) and r not in state.ban and sig%r==0
            assert all(any(((r**(v+1)-1)//(r-1))%z==0 for z in state.ban) for v in range(2,low,2))
        bound=parent**h*prod(r**low for r,low in branches[h].items())
        if h in (2,8):
            # If one branch owner has exponent exactly six it forces an extra
            # distinct zero-return ordinary satellite; otherwise it pays eight.
            for r,z in ((619,3389),(1489,10905860873027249431)):
                assert z not in dict(state.exact) and z not in branches[h] and z not in state.ban and z!=parent
                assert _prime(z) and z<2*p**first-1 and pow(z,7735,p)!=1 and D%z
                assert ((r**7-1)//(r-1))%z==0
                bound*=min(z*z,r*r)
        opts.append(bound)
    ordinary=min(opts)
    premium=ordinary//3461
    assert premium*3461==ordinary
    block=D//3461; w=p**173
    assert gcd(block,3461*173*p)==1 and (w-1)%block==0
    lifts={d:{b:(m,rr) for b,m,rr in _root_ladder(p,d,g-first)} for d in _orders(p-1) if d>1 and d%2 and 3**(d-1)<=C}
    surv=Counter(); windows={}; calc=Counter(); positions=[]; shape_rows=[]; crt_rows=[]
    for i in range(first,g+1):
        m=p**i; q0=2*m-1; j=g-i
        if q0>min(H,cap(i)//ordinary):continue
        assert w%(p*m)==0
        for b in range(j+1):
            pb=p**b; k=j-b; Z=m*pb
            # Impossible irrespective of location via bare ordinary cost. At b=0
            # the emitter can overlap named zero-return supports, so don't charge them.
            if 2*q0**2*pb*p**(4*k)*(ordinary if b else 1)>3*(C<<f[k]):continue
            assert 2*q0**2*pb>3*H
            assert 2*q0**2*pb>3*H*3461
            assert w%(p*Z)==0
            if q0*Z*min(w,q0)*(premium if b else 1)>=H*w*(w//Z+4):continue
            if 3461*q0**3>=6*C*m*13**(4-_vp(S,13)[0]):continue
            positions.append((i,b))
            if not b:
                calc['zero']+=1
                continue
            for d,table in lifts.items():
                mod,rr=table[b]; M=346*mod; rs=tuple(clr(r,mod,346) for r in rr)
                h=d-1
                while min(rs)**h<=(C<<f[k])//(q0*p**(4*k)*ordinary):
                    # Because r>2*173, all cyclotomic divisors of sigma(r^h)
                    # carrying q have order e|h+1, with no ramification (q>h+1).
                    for e in _orders(h+1)[1:]:
                        Q=clr(m-1,m,4*e)
                        assert Q>=q0 and Q>h+1
                        A=(C<<f[k])//(Q*p**(4*k)*ordinary)
                        F=(346*Q*pb+346)//347
                        V=(346*Q**2*pb*premium+347*H-1)//(347*H)
                        T=H//(Q*premium)
                        if A<F or Q*Z*min(w,Q)*premium>=H*w*(w//Z+4):
                            shape_rows.append((d,h,e,'input' if A<F else 'back edge')); continue
                        shape_rows.append((d,h,e,'CRT'))
                        if 3461*Q**3>=6*C*m*13**(4-_vp(S,13)[0]):continue
                        for c in range(1,h+1):
                            lo=max(rt(V-1,c)+1,rt(F-1,h)+1)
                            hi=min(rt(block,c),rt(A,h),rt(T,h-c) if h!=c else block)
                            if hi<lo:
                                crt_rows.append((c,'empty interval')); continue
                            for r in rs:
                                r1=lo+(r-lo)%M
                                if r1>hi:
                                    crt_rows.append((c,'no progression')); continue
                                s=block*pow(r,-c,M)%M or M
                                hi1=min(hi,rt(block//s,c))
                                if hi1<r1:
                                    assert r1**c*s>block
                                    crt_rows.append((c,'complement too large',r1**c*s//block)); continue
                                n=(hi1-r1)//M+1; ns=(block//r1**c-s)//M+1
                                if min(n,ns)<=500:
                                    calc['div']+=min(n,ns)
                                    if n<=ns:
                                        if all(block%(r1+k*M)**c for k in range(n)):continue
                                    else:
                                        if not any((not block%z and (t:=rt(block//z,c))**c==block//z and r1<=t<=hi1 and t%M==r) for z in range(s,s+ns*M,M)):continue
                                surv[i,b,d,h,e,c]+=1
                                windows[i,b,d,h,e,c]=max(windows.get((i,b,d,h,e,c),0),min(n,ns))
                    h+=2*d
    assert positions==[(112,37)] and shape_rows==[(5,4,5,'CRT')]
    assert not surv and not calc['zero'] and not calc['div']
    return {'minimum_linear_return': next(i for i in range(first,g+1) if cap(i)//ordinary>=2*p**i-1),
            'coarse_locations':positions,'shapes':shape_rows,'crt':crt_rows,'cpu_seconds':process_time()-started}


if __name__=='__main__':
    bound,state=_seed(open_queries()['13x4.f172'].seed())
    print('PROVED 13x4.f172:',certify(bound,state,_arithmetic(state)))
