"""Exact compulsory-owner axes after role-aware, disjoint input/return pricing."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import B,T,S,SIG,VP,EXPECTED,scope,factors,init,prime,strip,losses,state


def floor(x):
    return len(str(int(x)))-1


def parts(rows, owners, D):
    blocks=[]
    for p,e in rows.items():
        # Split by actual sigma output, not by possibly overlapping claim lists.
        n=strip(SIG(p,e)//(1+e%2),rows.keys()|owners.keys())
        if n==1:continue
        shared=[z for z in blocks if gcd(n,z)>1]
        blocks=[z for z in blocks if z not in shared]
        blocks.append(n*prod(shared))
    assert prod(blocks)==strip(D,owners) and all(gcd(z,w)==1 for i,z in enumerate(blocks) for w in blocks[:i])
    return blocks


@cache
def parity(z):
    return 1 if isqrt(z)**2==z else next((a for a in range(3,10001,2) if VP(z,a)%2),10001)


def exact(h,extra=(),hints=(),*,banned=()):
    rows=scope(h)
    assert h%2==0 and not rows.keys()&dict(extra).keys() and len(dict(extra))==len(extra)
    rows.update(extra)
    loc=[[p,e] for p,e in rows.items()]
    assert all(prime(p) and e>0 for p,e in rows.items())
    assert not set(banned)&rows.keys() and all(prime(p) for p in banned)
    data=state(rows)
    result=dict(scope=[18,h,*[x for row in extra for x in row]],rows=loc)
    if data is None:return result|dict(closed=True,reason='exact fixed state')
    X,out,D=data
    ban=prod(banned)
    if gcd(out,ban)>1:return result|dict(closed=True,reason='proved absent output prime')
    cap=B//X
    g,k=(rows[p]-VP(out,p) for p in (T,S)); assert min(T,S)>cap.bit_length()+1
    # Deterministically certify every small candidate only when it is compelled.
    from Scope import O
    owners={p:VP(D,p) for p in set((*factors(h),*hints,*O.primes(3000))) if D%p==0}
    assert all(prime(p) for p in owners)
    ab=F(out,X)
    eu=any(e%2 for e in rows.values())
    ext=B//(X*D)
    opts={p:[] for p in sorted(owners)}
    specials={p:[] for p in opts}
    for p,c in owners.items():
        e=c+c%2
        m=e if eu or p%4!=1 else min(e,c+(1-c)%4)
        ab*=F(SIG(p,m),p**m)
        for e in range(c,c+ext.bit_length()+1):
            w=p**e; v=w//p**c
            if v>ext:break
            if e%2 and (eu or p%4!=1 or e%4!=1):continue
            s=SIG(p,e)
            if gcd(s,ban)>1 or any(VP(s,q)+VP(out,q)>a for q,a in rows.items()):continue
            i,u=VP(s,T),VP(s,S)
            a=F(w,T**(2*i)*S**(2*u))
            # Interior named q is covered by its full odd row (including e=1).
            # For named exterior emitter strip all bases that cannot be q.
            C=strip(s//(1+e%2),rows.keys()|owners.keys()); C//=gcd(C,D)
            z=(e,v,i,u,a,C)
            (specials if e%2 else opts)[p].append(z)
    if ab>2:return result|dict(closed=True,reason='strict partial abundance')
    no_ord=[p for p,tab in opts.items() if not tab]
    if no_ord:
        if len(no_ord)>1 or not specials[no_ord[0]]:
            return result|dict(closed=True,reason='mandatory-owner exponent conflict')
        return result|dict(closed=False,reason='unsupported mandatory Euler comparator')
    minima={p:min(o[4] for o in tab) for p,tab in opts.items()}
    mass={p:min(o[1] for o in tab) for p,tab in opts.items()}
    E=prod(mass.values()); Y=T**g*S**k
    bank,nl,*_=losses(T,S,g,k,cap,tuple(sorted(rows.keys()|owners.keys()|set(banned))),eu)
    raw=F(X*Y*Y*prod(minima.values()),bank)
    alt=max(1,nl,*(minima[p]/o[4] for p,tab in specials.items() for o in tab))
    # A necessary exact-height spectrum for each ordinary owner, taking the union
    # of all possible Euler positions. Each bucket stores the global upper bound
    # on that role's refund, relative to raw.
    P=parts(rows,owners,D)
    A=prod(P); premiums={z:parity(z) for z in P}; J=prod(premiums.values())
    # Exclude the emitter's own anonymous block, if any, and no other block.
    reserve=min([A*J,*[(A//z)*(J//premiums[z]) for z in P]])
    outside=B//(X*(D//A)*E*reserve)
    tag=('other','interior','exterior_unnamed','exterior_named')
    rmax={t:F(1) for t in tag}; rmax['other']=alt
    shape={t:set() for t in tag[1:]}
    if not eu:
        th=[T**i for i in range(g+1)]
        sh=[S**u for u in range(k+1)]
        for (i,x),(u,y) in product(enumerate(th),enumerate(sh)):
            M=x*y
            q0=max(5,2*M-1)
            single=F(M*M,q0)
            if raw>B*single:continue
            # An interior linear Euler prime belongs to one anonymous block;
            # every other carrier contributes one proved parity top-up.
            for z in P:
                if X*D*E*(J//premiums[z])>B:continue
                if q0*((-z)%M or M)>z:continue
                rmax['interior']=max(rmax['interior'],single); shape['interior'].add((i,u))
            if q0*E>ext:continue
            if 2*q0*q0<3*outside:
                L=(3*outside-1)//(2*q0*q0)
                # Maximal H=T^a*S^b dividing the unused return demand below L.
                H=0
                for a in range(g-i+1):
                    if th[a]>L:break
                    b=min(k-u, len(sh)-1)
                    while th[a]*sh[b]>L:b-=1
                    H=max(H,th[a]*sh[b])
                if H:
                    j=min(single,F(3*M*M*H,2*q0*q0))
                    if raw<=B*j:
                        rmax['exterior_unnamed']=max(rmax['exterior_unnamed'],j)
                        shape['exterior_unnamed'].add((i,u))
            for p,tab in opts.items():
                for _,v,a,b,ratio,C in tab:
                    if a+i>g or b+u>k or q0*(E//mass[p])*v*J>ext:continue
                    qhi=C//((-C)%M or M)
                    if qhi<q0:continue
                    j=single*minima[p]/ratio
                    if raw<=B*j:
                        rmax['exterior_named']=max(rmax['exterior_named'],j)
                        shape['exterior_named'].add((i,u))
    lo={t:raw/rmax[t] for t in (tag[:1] if eu else tag)}
    dead={t for t,n in lo.items() if n>B}
    return result|dict(closed=len(dead)==len(lo), floors={t:floor(n) for t,n in lo.items()},
                       strict_roles=sorted(dead), coordinates={t:len(p) for t,p in shape.items()},
                       owners={str(p):[c,len(opts[p])] for p,c in sorted(owners.items())},
                       anonymous_block_floors=[floor(z) for z in P],
                       anonymous_parity=list(premiums.values()))


def axis(h,r,extra=(),*,auth=None):
    # Enumerate *every* exact raw height; an independent child proof is optional.
    if auth is None:
        init()
        auth=prime
    else:
        from Scope import O
        O.owner_registry=lambda:auth
    rows=scope(h)
    assert len(dict(extra))==len(extra) and not rows.keys()&dict(extra).keys()
    rows.update(extra)
    X,_,D=state(rows)
    assert auth(r) and r not in rows and D%r==0
    c=VP(D,r)
    top=0
    seen=[]
    while X*(D//r**c)*r**(c+top)<=B:
        e=c+top
        if state(rows|{r:e}) is not None:seen.append(e)
        top+=1
    assert c+top-1>=c and X*(D//r**c)*r**(c+top-1)<=B<X*(D//r**c)*r**(c+top)
    return seen,c+top


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('h',type=int,nargs='*')
    p.add_argument('--axis',type=int)
    args=p.parse_args(); init()
    for h in args.h or EXPECTED[1:]:
        if args.axis is None:print(json.dumps(exact(h)),flush=True)
        else:
            heights,tail=axis(h,args.axis)
            print(json.dumps(dict(h=h,axis=args.axis,heights=heights,tail=tail)),flush=True)
            for e in heights:print(json.dumps(exact(h,((args.axis,e),))),flush=True)


if __name__=='__main__':main()
