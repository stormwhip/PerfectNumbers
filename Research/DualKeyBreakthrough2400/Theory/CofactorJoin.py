"""Bounded two-list CRT join; never loops through the full Cartesian product."""
from bisect import bisect_left,bisect_right
from functools import reduce
from math import prod,gcd,isqrt

def cert(Z,l,c,a,U,R,P):
    opts=[]
    for t in P:
        if t==l or Z%t==0:continue
        d=gcd(t-1,c)
        if d<=1:continue
        ok=[y for y in range(1,t) if pow(Z*pow(y,-a,t)%t,(t-1)//d,t)==1]
        if ok:opts.append((t,ok))
        else:return dict(primes=[t],extra=[],candidates=0,tested=0,upper=str(U))
        if len(opts)>=60:break
    groups=[[(2*l,[1])],[]];sz=[1,1];mod=2*l
    if (c,a)==(19,1):
        # Balance the smallest nine useful moduli explicitly rather than greedily.
        from itertools import combinations
        top=[w for w in opts if (w[0]-1)%19==0][:9]
        assert len(top)==9
        masks=range(1<<9)
        idx=min(masks,key=lambda m:max(prod(len(o) for i,(t,o) in enumerate(top) if (m>>i)&1),prod(len(o) for i,(t,o) in enumerate(top) if not (m>>i)&1)))
        for i,(t,o) in enumerate(top):
            side=(idx>>i)&1;groups[side].append((t,o));sz[side]*=len(o);mod*=t
        opts=[w for w in opts if w not in top]
    while True:
        s=0 if sz[0]<sz[1] else 1
        trial=[(max(sz[1-s],sz[s]*len(ok)) + (sz[0]*sz[1]*len(ok)*U)//(mod*t),t,ok) for t,ok in opts if sz[s]*len(ok)<=4_000_000]
        if not trial:break
        v,t,ok=min(trial)
        if v>=max(sz)+sz[0]*sz[1]*U//mod:break
        groups[s].append((t,ok));sz[s]*=len(ok);mod*=t;opts=[z for z in opts if z[0]!=t]
    if mod<U or sz[0]*sz[1]*U//mod>15_000_000:return dict(undecided=True,estimate=sz[0]*sz[1]*U//mod,upper=str(U))
    def residues(group):
        mod=1;rs=[0]
        for t,ok in group:
            u=pow(mod,-1,t);rs=[x+mod*((y-x)*u%t) for x in rs for y in ok];mod*=t
        return mod,rs
    m1,xs=residues(groups[0]);m2,ys=residues(groups[1]); assert m1*m2==mod
    # y=(u+v) mod mod with u, v the two CRT idempotents.
    h1=(m2*pow(m2,-1,m1))%mod;h2=(m1*pow(m1,-1,m2))%mod
    ys=sorted(y*h2%mod for y in ys);n=k=0;aux=sorted(opts,key=lambda t:len(t[1])/t[0])[:8];aux=[(t,set(ok)) for t,ok in aux]
    for x in xs:
        u=x*h1%mod
        for minus in (0,mod):
            i=bisect_left(ys,R+minus-u);j=bisect_right(ys,U+minus-u)
            for t0 in range(i,j):
                y=u+ys[t0]-minus;n+=1
                if all(y%t in ok for t,ok in aux):
                    k+=1
                    if Z%(y**a)==0:
                        # A genuine survivor must be recorded, don't certify the case.
                        return dict(undecided=True,factor=str(y),upper=str(U))
    return dict(groups=[[t for t,o in g] for g in groups],extra=[t for t,o in aux],candidates=n,tested=k,upper=str(U))
