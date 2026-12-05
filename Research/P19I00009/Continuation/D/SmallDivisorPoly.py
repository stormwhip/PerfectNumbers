"""Cold helper for integer-polynomial small-divisor band certificates."""
from fractions import Fraction
from math import gcd,lcm


def primitive(q):
    q=list(q)
    while q and not q[-1]:q.pop()
    if not q:return ()
    d=lcm(*(x.denominator for x in q));a=[int(x*d) for x in q];g=gcd(*a)
    return tuple(Fraction(x//g) for x in a)


def negative_remainder(a,b):
    a=list(a)
    while a and len(a)>=len(b):
        k=len(a)-len(b);c=a[-1]/b[-1]
        for i,v in enumerate(b):a[k+i]-=c*v
        while a and not a[-1]:a.pop()
    return primitive(-v for v in a)


def negative_remainder_integer(a,b):
    # Each elimination is a positive rescaling of rational long division;
    # primitive normalization also divides by a positive integer.
    a=[x.numerator for x in a];b=tuple(x.numerator for x in b)
    lead=b[-1];scale=abs(lead);sg=1 if lead>0 else -1
    while a and len(a)>=len(b):
        k=len(a)-len(b);c=a[-1]*sg
        a=[scale*x for x in a]
        for i,v in enumerate(b):a[i+k]-=c*v
        while a and not a[-1]:a.pop()
        if a:
            z=gcd(*a)
            if z!=1:a=[x//z for x in a]
    return tuple(Fraction(-x) for x in a)


def squarefree(a,rem=negative_remainder):
    p=primitive(map(Fraction,a));q=primitive(i*x for i,x in enumerate(p) if i)
    if not q:return p
    u,v=p,q
    while v:u,v=v,rem(u,v)
    if len(u)==1:return p
    a=list(p);c=[Fraction(0)]*(len(p)-len(u)+1)
    while a and len(a)>=len(u):
        k=len(a)-len(u);z=a[-1]/u[-1];c[k]=z
        for i,v in enumerate(u):a[k+i]-=z*v
        while a and not a[-1]:a.pop()
    assert not a
    return primitive(c)


def sign_half(poly,a):
    # Evaluate sign at a/2 using a common positive power of two.
    y=0;scale=1
    for c in reversed(poly):
        assert c.denominator==1
        y=y*a+c.numerator*scale;scale*=2
    return (y>0)-(y<0)


def integer_roots(coeff,width,*,fast=False):
    """Find every integer root 0..width, using a square-free Sturm chain."""
    rem=negative_remainder_integer if fast else negative_remainder
    p=squarefree(coeff,rem);assert p
    if len(p)==1:return []
    s=[p,primitive(i*x for i,x in enumerate(p) if i)]
    while (r:=rem(s[-2],s[-1])):s.append(r)
    def changes(a):
        # If a noninteger endpoint is itself a rational root, take the
        # right-hand sign of every chain term. Any such root is irrelevant.
        sg=[]
        for x in s:
            while not (z:=sign_half(x,a)):
                x=primitive(i*c for i,c in enumerate(x) if i)
                assert x
            sg.append(z)
        return sum(x!=y for x,y in zip(sg,sg[1:]))
    out=[];stack=[(0,width,changes(-1),changes(2*width+1))]
    while stack:
        a,b,va,vb=stack.pop()
        assert va>=vb
        if va==vb:continue
        if a==b:
            if not sign_half(p,2*a):out.append(a)
            continue
        m=(a+b)//2;v=changes(2*m+1)
        stack.extend(((m+1,b,v,vb),(a,m,va,v)))
    return out


def divided_poly_certificate(f,m,Z,g,M,X,*,residue_screen=False):
    """Check f(y) multiple of d^m whenever d=g+My divides Z."""
    assert 1<=m<=6 and f and len(f)<=20 and any(f) and all(type(a) is int for a in f)
    assert sum(abs(a)*X**i for i,a in enumerate(f))<g**m
    # Expand integer polynomial f((t-g)/M)*M^degree in t.
    a=[0]
    for i,v in enumerate(reversed(f)):
        b=[-g*a[0],*(a[j-1]-g*a[j] for j in range(1,len(a))),a[-1]]
        a=b;a[0]+=v*M**i
    assert all((a[i] if i<len(a) else 0)%Z**(m-i)==0 for i in range(m))
    if residue_screen:
        # Empty root set modulo any modulus rules out integer roots. Use
        # small primes only as a shortcut; fallback exact Sturm is unchanged.
        for q in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73):
            a=tuple(x%q for x in f)
            if not any(_mod_zero(a,r,q) for r in range(q)):return []
    return integer_roots(f,X,fast=residue_screen)


def _mod_zero(a,r,q):
    v=0
    for x in reversed(a):v=(v*r+x)%q
    return not v
