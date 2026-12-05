"""Cold exact CRT band's bounded modular certificate (degree <=12)."""
from hashlib import sha256
from math import gcd,isqrt
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'D'))
from SmallDivisorPoly import integer_roots


def band_roots(f,m,Z,g,M,X):
    assert any(f) and all(type(x) is int for x in f)
    assert sum(abs(x)*X**i for i,x in enumerate(f))<g**m
    # Expanded M^degree f((t-g)/M): each t^i coefficient for i<m
    # must contain Z^(m-i), yielding d^m | f(x) for d=g+Mx | Z.
    a=[0]
    for i,v in enumerate(reversed(f)):
        a=[-g*a[0],*(a[j-1]-g*a[j] for j in range(1,len(a))),a[-1]]
        a[0]+=v*M**i
    assert all((a[i] if i<len(a) else 0)%Z**(m-i)==0 for i in range(m))
    for q in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73):
        z=tuple(c%q for c in f)
        if all(sum(c*pow(r,i,q) for i,c in enumerate(z))%q for r in range(q)):
            return []
    return integer_roots(f,X)


def bands(w,a,b):
    e,v,r,lo,hi,Z,M,L,U,C,V,N,K=w
    assert e in (2,4) and 0<lo<=L<=U<=hi and 0<C<=V and gcd(Z,M)==gcd(r,M)==1
    assert L%M==U%M==r and C%M==V%M==Z*pow(r,-1,M)%M
    assert (N,K)==(1+(U-L)//M,1+(V-C)//M)
    top=isqrt(Z);top+=top*top<Z
    for side,(l,h) in enumerate(((L,U),(C,V))):
        g=max(l,top);g+=(l-g)%M
        while g<=h:
            X=(min(h,(a*g-1)//b)-g)//M
            assert X>=0
            yield side,g,X
            g+=(X+1)*M


def certify(wide,package,ratio):
    assert __debug__ and tuple(package['ratio'])==ratio and len(package['classes'])==len(wide)
    a,b=ratio;assert a>b>0
    digest=sha256(json.dumps(wide,separators=(',',':')).encode()).hexdigest()
    assert package['geometry_sha256']==digest
    n=polys=roots=0
    for w,cs in zip(wide,package['classes']):
        e,v,r,lo,hi,Z,M,*_=w; ss=list(bands(w,a,b));assert len(cs)==len(ss)
        for (side,g,X),q in zip(ss,cs):
            n+=1
            if X:
                m,f=q;assert 1<=m<=6 and 1<=len(f)<=13
                rr=band_roots(f,m,Z,g,M,X);polys+=1
            else:
                assert q is None;rr=[0]
            roots+=len(rr)
            for x in rr:
                d=g+M*x
                if Z%d==0:
                    v=d if not side else Z//d
                    assert not (lo<=v<=hi and v%M==r),'exact candidate divisor remains'
    return dict(geometry_sha256=digest,classes=len(wide),bands=n,polynomials=polys,root_candidates=roots,closed=True)
