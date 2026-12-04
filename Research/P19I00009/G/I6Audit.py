"""Independent no-parity rebuild of D's exact v137=6 exterior/order proof."""
from fractions import Fraction
from itertools import product
import json
from math import gcd, isqrt, prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Rebuild import A,B,N,P,Q,T,arithmetic,registry,sigma,vp
sys.path.insert(0,str(N/'LeadCells'))
sys.path.insert(0,str(P))
from BanCost import admissible_ratio, theorem
import ManyTargets as Price


def strip(n, primes):
    for p in primes:
        n//=p**vp(n,p)
    return n


def main():
    assert __debug__ and theorem()
    q2=Q[2]
    p=187304926621
    rows={19:30,T:2,q2:6,A:16,p:16,137:6}
    hints=(8933,745603139)
    reg=registry()
    assert all(reg(z) for z in set(rows)|set(hints)) and prod(hints)==sigma(137,6)
    X,S,D,ok=arithmetic(tuple(rows.items()))
    assert ok
    ts=(q2,A,p,T)
    gaps=tuple(rows[z]-vp(S,z) for z in ts)
    assert all(g>0 for g in gaps)
    ext=B//(X*D)
    Y=prod(z**g for z,g in zip(ts,gaps))
    prev=Price.ratio
    Price.ratio=admissible_ratio
    try:
        raw,refund,ordinary,_,actual=Price.cost(rows,ts,hints,details=True)
    finally:
        Price.ratio=prev
    assert gaps==tuple(actual) and raw>refund*B
    assert set(hints)<=set(ordinary) and all(reg(z) and D%z==0 for z in ordinary)
    full=[sigma(z,e) for z,e in rows.items()]
    out=[strip(z,set(ordinary)|set(rows)) for z in full]
    assert prod(out)==strip(D,ordinary)
    assert all(gcd(z,w)==1 for i,z in enumerate(out) for w in out[i+1:])
    options={}
    E={}
    for r,cost in ordinary.items():
        c=vp(D,r)
        e=c+c%2
        opts=[]
        while r**(e-c)<=ext:
            s=sigma(r,e)
            if all(vp(s,z)+vp(S,z)<=h for z,h in rows.items()):
                u=tuple(vp(s,z) for z in ts)
                z=admissible_ratio(r,e,ts,gaps,rows,S)
                if z is not None:
                    C=strip(s,set(rows)|set(ordinary))
                    C//=gcd(D,C)
                    opts.append((u,r**(e-c),C,z))
            e+=2
        options[r]=opts
        E[r]=min(q[1] for q in opts)
        assert min(q[-1] for q in opts)==cost
    EE=prod(E.values())
    cap_anon=B//(X*(D//max(out))*EE)
    # independently derive using only the no-parity reserve. Every intact block
    # is paid, with at most the largest block removed for the ordinary emitter.
    assert D%max(out)==0
    windows=[]
    candidate=[]
    count=0
    for ix in product(*(range(g+1) for g in gaps)):
        M=prod(z**i for z,i in zip(ts,ix))
        cut=int(Fraction(B*M*M,raw)); lo=max(3,2*M-1)
        if cut<lo:
            continue
        # Even the unstripped internal complementary divisor check is empty.
        assert all(lo*((-z)%M or M)>z for z in full)
        hi=0
        if lo*EE<=ext:
            h_upper=(3*cap_anon-1)//(2*lo*lo)
            a0=2*lo*lo*raw.numerator
            b0=3*B*M*M*raw.denominator
            h_lower=(a0+b0-1)//b0
            if h_lower <= min(h_upper,Y//M):
                for iz in product(*(range(g-i+1) for g,i in zip(gaps,ix))):
                    H=prod(z**i for z,i in zip(ts,iz))
                    if not h_lower<=H<=h_upper:
                        continue
                    assert Y%(M*H)==0
                    best=isqrt(min((3*cap_anon-1)//(2*H),b0*H//(2*raw.numerator)))
                    hi=max(hi,min(best,ext//EE))
        for r,opts in options.items():
            for u,extra,C,z in opts:
                if any(a+b>g for a,b,g in zip(u,ix,gaps)):
                    continue
                t=min(ext//(EE//E[r]*extra),int(Fraction(B*M*M*ordinary[r],raw*z)),C//((-C)%M or M))
                hi=max(hi,t)
        # Also intersect original generic linear emitter bound.
        hi=min(hi,ext,cut,isqrt(int(Fraction(3*B*M*Y*max([1,*ordinary.values()]),2*raw))))
        if hi<lo:
            continue
        a=1 if M>1 else 3
        while gcd(a,prod(ts))>1:
            a+=2
        b=(hi+1)//(2*M)
        b-=(b%2==0)
        while b>=a and gcd(b,prod(ts))>1:
            b-=2
        if a>b:
            continue
        windows.append([list(ix),a,b])
        for k in range(a,b+1,2):
            count+=1
            q=2*M*k-1
            if gcd(k,prod(ts))>1 or D%q==0 or any(pow(c,q-1,q)!=1 for c in (2,3,5,7,11,13,17,19,23)):
                continue
            H=0
            w=1
            while 3*w*X*q<=B:
                w*=3
                H+=1
            lim=H+1
            assert q>lim and all((q-1)%d for d in range(3,lim+1,2))
            candidate.append([list(ix),k,str(q),lim])
    assert len(windows)==37 and len(candidate)==2
    print(json.dumps({'windows':windows,'tested':count,'ordinary_order_empty':candidate,
                      'strict_named_nonlinear_floor':len(str(int(raw/refund)))-1}))


if __name__=='__main__':
    main()
