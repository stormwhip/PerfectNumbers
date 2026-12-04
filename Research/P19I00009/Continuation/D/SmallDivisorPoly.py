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


def squarefree(a):
    p=primitive(map(Fraction,a));q=primitive(i*x for i,x in enumerate(p) if i)
    if not q:return p
    u,v=p,q
    while v:u,v=v,negative_remainder(u,v)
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


def integer_roots(coeff,width):
    """Find every integer root 0..width, using a square-free Sturm chain."""
    p=squarefree(coeff);assert p
    if len(p)==1:return []
    s=[p,primitive(i*x for i,x in enumerate(p) if i)]
    while (r:=negative_remainder(s[-2],s[-1])):s.append(r)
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


def divided_poly_certificate(f,m,Z,g,M,X):
    """Check f(y) multiple of d^m whenever d=g+My divides Z."""
    assert 1<=m<=6 and f and len(f)<=20 and any(f) and all(type(a) is int for a in f)
    assert sum(abs(a)*X**i for i,a in enumerate(f))<g**m
    # Expand integer polynomial f((t-g)/M)*M^degree in t.
    a=[0]
    for i,v in enumerate(reversed(f)):
        b=[-g*a[0],*(a[j-1]-g*a[j] for j in range(1,len(a))),a[-1]]
        a=b;a[0]+=v*M**i
    assert all((a[i] if i<len(a) else 0)%Z**(m-i)==0 for i in range(m))
    return integer_roots(f,X)
