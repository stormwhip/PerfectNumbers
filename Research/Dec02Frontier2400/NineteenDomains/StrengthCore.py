"""Exact refinement: fixed-row capacity, abundance support, disjoint anonymous blocks."""
from FrozenCore import *
from fractions import Fraction as F
from math import gcd, prod, isqrt
from functools import cache
from itertools import count

@cache
def abundance(z,f):
    return F(C.sigma(z,f),z**f)

@cache
def first(z,h,odd,bad):
    if odd and not C.euler(z,bad):return None
    f=h+((1-h)%4 if odd else h%2)
    for f in count(f,4 if odd else 2):
        if C.permitted(z,f,bad):return f

def branch_context(s, rr):
    """Abundance lower bound for distinct rows and required roots, optional Euler."""
    bad=set(s.bad)
    I=prod(abundance(z,e) for z,e in s.rows.items())
    hs={z:C.valuation(s.D,z) for z in rr}
    exclusions=[]
    for _ in range(100):
        ban=tuple(sorted(bad))
        ab={z:abundance(z,first(z,h,False,ban)) for z,h in hs.items()}
        ds={z:min(F(1), abundance(z,f)/ab[z]) for z,h in hs.items()
            if not s.fixed_euler and (f:=first(z,h,True,ban)) is not None}
        a0=I*prod(ab.values()); a=a0*min([F(1),*ds.values()])
        if a>2:
            return dict(impossible=True,absent=exclusions)
        new=[]
        for p in (3,5,7,11,13,17,23,29,31,37,41,43,47,53,59,61,67,71):
            if p in s.rows or p in bad or s.D%p==0:continue
            b0=first(p,1,False,ban)
            b1=first(p,1,True,ban) if not s.fixed_euler else None
            if min(a*abundance(p,b0), (a0*abundance(p,b1) if b1 else F(3)))>2:new.append(p)
        if not new:
            return dict(impossible=False,absent=exclusions,ab0=a0,ab=ab,ds=ds,hs=hs)
        exclusions += new
        bad.update(new)
    raise RuntimeError('unbounded support iteration')

def bound(s, roots, edges, head, ctx):
    """Joint optional Euler accounting with exact per-emitter capacity and abundance tests."""
    nodes=set(roots)|{a for a,b in edges}
    pool=s.X*s.D*prod(a for a,b in edges)
    kids={z:[] for z in nodes}
    for child,parent in edges:kids[parent].append(child)
    kp={z:prod(kids[z]) for z in nodes}
    cap=[(z,z**(f-C.valuation(s.S,z)+1)) for z,f in s.rows.items()]
    h0=ctx['hs']
    ab=ctx['ab']; ds=ctx['ds']; a0=ctx['ab0']
    res = {z:min([F(1),*(d for p,d in ds.items() if p!=z)]) for z in nodes}
    cut_even={z:a0/ab.get(z,1)*res[z] for z in nodes}
    cut_odd={z:a0/ab.get(z,1) for z in nodes}
    ban=s.bad
    @cache
    def local(z,f,odd):
        if not C.permitted(z,f,ban):return None
        if (cut_odd[z] if odd else cut_even[z])*abundance(z,f)>2:return None
        S=C.sig_odd(z,f)
        if any(S%m==0 for _,m in cap):return None
        U=C.nonsupport(S,pool)
        live=gcd(S,kp[z]);a=[]
        if live>1:
            a=[(p,C.valuation(S,p)) for p in kids[z] if live%p==0]
        return z**f*U,a
    @cache
    def node(z,h):
        plain=op=B+1
        for odd in (False,True):
            if odd and (s.fixed_euler or not C.euler(z,ban)):continue
            step=4 if odd else 2; f=h+((1-h)%4 if odd else h%2); n=0
            while n<head and z**f < (op if odd else plain):
                l=local(z,f,odd)
                if l is not None:
                    n+=1
                    v,ch=l; sub=[node(p,t) for p,t in ch];v*=prod(a for a,b in sub)
                    if not odd:
                        plain=min(plain,v)
                        v=min([v]+[v//a*b for a,b in sub])
                    op=min(op,v)
                f+=step
            tail=z**f;op=min(op,tail)
            if not odd:plain=min(plain,tail)
        return plain,op
    pairs=[node(z,h) for z,h in h0.items()]
    U=s.D//prod(z**h for z,h in h0.items())
    all_even=s.X*U*prod(a for a,b in pairs)
    opt=min([all_even]+[all_even//a*b for a,b in pairs]);node.cache_clear();local.cache_clear()
    return opt,all_even,U

@cache
def phi(z,d):
    n=z**d-1
    for j in range(1,d):
        if d%j==0:n//=phi(z,j)
    return n

def block_groups(s,U):
    groups=[]
    for z,f in s.rows.items():
        for d in range(1,f+2):
            if (f+1)%d:continue
            n=gcd(phi(z,d),U)
            if n<=1:continue
            keep=[]
            for r in groups:
                if gcd(n,r)>1:n=n*r//gcd(n,r)
                else:keep.append(r)
            groups=keep+[n]
    # Move each supported prime's full valuation from U into its unique group.
    groups=[gcd(U, pow(g, U.bit_length(), U)) for g in groups]
    assert prod(groups)==U and all(gcd(u,v)==1 for i,u in enumerate(groups) for v in groups[i+1:])
    return sorted(groups)

@cache
def least_factor_floor(n,R):
    """One plus highest complete trial scope, or exact smallest factor if found."""
    for p in primes(R):
        if n%p==0:return p
    return R+1

@cache
def primes(R): return L.prime_list(R)

def parity(s, roots, edges, opt, even, U, R):
    assert gcd(U,s.X*prod(roots)*prod(z for z,t in edges))==1
    nonE=[];maybeE=[]
    for n in block_groups(s,U):
        if isqrt(n)**2==n:continue
        a=least_factor_floor(n,R)
        (nonE if n%4==3 else maybeE).append(a)
    allgain=prod(nonE)*prod(maybeE)
    spare=allgain//max([1,*maybeE])
    if s.fixed_euler:return opt*allgain
    return min(opt*allgain,even*spare)
