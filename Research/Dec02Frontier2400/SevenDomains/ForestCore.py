"""Standalone bounded-size outgoing forest arithmetic with fixed-prime capacities.

A validated owner tree charges at most one provenance for each named prime, and
only actual sigma factors activate its children. Never infer primality of a residual.
"""
from math import gcd, isqrt, prod
from functools import cache
from DomainCore import B, must, odd, prime64, strip, val, State


def point_add(P, Q, a, n):
    if P is None: return Q
    if Q is None: return P
    x,y=P; u,v=Q
    if x==u:
        if (y+v)%n==0: return None
        must(y==v,'ambiguous doubling')
        f,g=3*x*x+a,2*y
    else:
        f,g=v-y,u-x
    must(gcd(g,n)==1,'nonunit ec denominator')
    h=f*pow(g,-1,n)%n
    w=(h*h-x-u)%n
    return w,(h*(x-w)-y)%n


def point_mul(k, P, a, n):
    R=None
    while k:
        if k&1: R=point_add(R,P,a,n)
        k>>=1
        if k: P=point_add(P,P,a,n)
    return R


def certify_ecpp(number, chain):
    n=number
    for line in chain:
        v,t,k,a=map(int,line[:4]); x,y=map(int,line[4])
        must(v==n and n>3 and gcd(n,6)==1 and t*t<4*n and k>0,'ec shape',n)
        m=n+1-t
        must(m%k==0,'ec index',n)
        q=m//k
        must((isqrt(isqrt(n))+2)**2<q<n,'ec size',n)
        b=(y*y-x**3-a*x)%n
        must(gcd(4*a**3+27*b*b,n)==1,'ec discriminant',n)
        H=point_mul(k,(x%n,y%n),a,n)
        must(H is not None and point_mul(q,H,a,n) is None,'ec expansion',n)
        n=q
    must(prime64(n),'ec leaf',n)
    return True


def make_checker(ecpp):
    @cache
    def p(n):
        return prime64(n) or str(n) in ecpp and certify_ecpp(n,ecpp[str(n)])
    return p


def validate(st, roots, edges, head, ck):
    par=dict(edges); rs=set(roots); V=rs|par.keys()
    must(not st.conflict and 1<=head<=1024,'forest scope')
    must(len(par)==len(edges) and len(rs)==len(roots) and not rs&par.keys(),'duplicate')
    must(all(p not in st.rows and p not in st.ban and ck(p) for p in V),'forest vertex prime')
    must(all(st.D%p==0 for p in rs),'uncompelled root')
    must(all(st.D%p and q in V for p,q in edges),'uncompelled owner')
    kids={p:[] for p in V}
    for p,q in edges: kids[q].append(p)
    seen=set(); todo=list(rs)
    while todo:
        p=todo.pop(); must(p not in seen,'cycle'); seen.add(p); todo.extend(kids[p])
    must(seen==V,'unreachable')


def score(st, roots, edges, head, record=False, trace=False):
    """Modes (ordinary everywhere, Euler in at most one node below)."""
    kids={p:[] for p in roots}
    kids.update({p:[] for p,_ in edges})
    for p,q in edges:
        kids[q].append(p)
    U=st.X*st.D*prod(p for p,_ in edges)
    U2={p:prod(c) for p,c in kids.items()}
    c={p:val(st.D,p) for p in roots}
    base=st.X*st.D//prod(p**h for p,h in c.items())
    witness={}; active_edges=set()
    @cache
    def node(p,h,mode):
        if mode==1:
            opts=(0,) if st.fixed_euler else ((3,2) if p%4==1 and all((p+1)%b for b in st.ban) else (3,))
            result,md=min((node(p,h,x),x) for x in opts)
            if record: witness[p,h,mode]=md
            return result
        step=4 if mode==2 else 2
        e=h+((1 if mode==2 else 0)-h)%step
        best=B+1
        path=None
        n=0
        while n<head:
            x=p**e
            if x>=best: break
            if st.good(p,e):
                n+=1
                S=odd(p,e); C=strip(S,U)
                v=x*C; marked=None; active=[]
                g=gcd(S,U2[p])
                for r in kids[p] if g>1 else ():
                    if g%r: continue
                    if trace: active_edges.add((r,p))
                    k=val(S,r); w=node(r,k,0)
                    v*=w; active.append((r,k))
                    if mode==3:
                        z=node(r,k,1)
                        if z<w and (marked is None or z*marked[2]<marked[3]*w): marked=(r,k,w,z)
                if marked is not None: v=v//marked[2]*marked[3]
                if v<best: best,path=v,(e,C,active,marked)
            e+=step
        if p**e<best: best,path=p**e,(e,0,(),None)
        if record: witness[p,h,mode]=path
        return best
    xs={p:node(p,h,0) for p,h in c.items()}
    plain=base*prod(xs.values())
    best,mark=plain,None
    if not st.fixed_euler:
        for p,h in c.items():
            alt=plain//xs[p]*node(p,h,1)
            if alt<best: best,mark=alt,p
    if not record:
        return (best,active_edges) if trace else best
    def walk(p,h,mode):
        if mode==1: mode=witness[p,h,1]
        path=witness[p,h,mode]
        if path is not None:
            e,C,kids,m=path
            yield p,e,C
            for r,k in kids:
                yield from walk(r,k,1 if m and r==m[0] else 0)
    return best,[item for p,h in c.items() for item in walk(p,h,1 if p==mark else 0)]


def ban_extras(rows, witnesses, candidates):
    """Common support's minimum product with at most one Euler position."""
    from DomainCore import least_candidate, first_over, sig
    from fractions import Fraction as F
    s=State(rows)
    must(len(witnesses)==len(set(witnesses)) and all(p not in s.rows and s.D%p==0 for p in witnesses),'abundance root')
    base=F(*s.abundancy_fixed()); caps=tuple(p**(c+1) for p,c in s.capacity.items())
    even=[]; special=[]
    for p in witnesses:
        v=val(s.D,p); hi=first_over(p,B//(s.X*(s.D//p**v)),v)-1
        a=least_candidate(p,v,2,s.ban,caps,hi)
        e=least_candidate(p,v,4,s.ban,caps,hi) if p%4==1 and not s.fixed_euler else None
        even.append(None if a is None else F(sig(p,a),p**a))
        special.append(None if e is None else F(sig(p,e),p**e))
    ratios=[]
    for i in range(-1,len(witnesses)):
        if i>=0 and special[i] is None: continue
        vals=[special[j] if i==j else a for j,a in enumerate(even)]
        if all(a is not None for a in vals): ratios.append(base*prod(vals))
    if not ratios: return None
    lo=min(ratios)
    if lo>2: return None
    banned=[]
    for p in candidates:
        if p in s.rows or p in s.ban or s.D%p==0: continue
        hi=first_over(p,B//(s.X*s.D))-1
        a=least_candidate(p,1,2,s.ban,caps,hi)
        e=least_candidate(p,1,4,s.ban,caps,hi) if p%4==1 and not s.fixed_euler else None
        # Potential double Euler ignored: independent minima only weaken the lower bound.
        ways=[F(sig(p,k),p**k) for k in (a,e) if k is not None]
        if not ways or lo*min(ways)>2: banned.append(p)
    return banned


def transplant(st, roots, edges, maxdepth=None):
    fixed=set(st.rows)|set(st.ban)
    roots=sorted(({p for p in roots if p not in fixed and st.D%p==0})|
                 ({p for p,_ in edges if p not in fixed and st.D%p==0}))
    adj={}
    for p,q in edges:
        if p not in fixed and st.D%p:
            adj.setdefault(q,[]).append(p)
    seen=set(roots); todo=[(p,0) for p in roots]; out=[]
    while todo:
        q,depth=todo.pop()
        if maxdepth is not None and depth>=maxdepth: continue
        for p in adj.get(q,()):
            if p not in seen:
                seen.add(p); todo.append((p,depth+1)); out.append((p,q))
    return roots,out
