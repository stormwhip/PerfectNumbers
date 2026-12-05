"""Exact quadratic certificate for h14 residual divisors in two-sided CRT boxes.

Lattice reduction is not part of the verifier: load integer polynomials and
check ideal membership, strict scaled coefficient norms and every integer root.
"""
from argparse import ArgumentParser
from hashlib import sha256
from math import gcd,isqrt
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H20Exterior import run as exterior
from H14Square import P,Q


def roots(a,b,c):
    """All integer roots of c + b*x + a*x*x, without sign assumptions."""
    assert a or b or c
    if not a:return [-c//b] if b and c%b==0 else []
    d=b*b-4*a*c
    if d<0:return []
    r=isqrt(d)
    if r*r!=d:return []
    return sorted({n//(2*a) for n in (-b-r,-b+r) if n%(2*a)==0})


def bands(w,ratio=1000):
    e,v,r,lo,hi,Z,m,L,U,C,V,N,K=w
    assert e==2 and 0<lo<=L<=U<=hi and 0<C<=V and gcd(Z,m)==gcd(r,m)==1
    assert L%m==U%m==r and C%m==V%m==Z*pow(r,-1,m)%m
    assert N==1+(U-L)//m and K==1+(V-C)//m
    # At least one of the two possible prime/complement factors is >= sqrt(Z).
    top=isqrt(Z); top+=top*top<Z
    for side,(a,b) in enumerate(((L,U),(C,V))):
        g=max(a,top); g+=(a-g)%m
        while g<=b:
            # Include both integer endpoints, then start at the next
            # point of this same progression (no overlap or missing x).
            hi=min(b,ratio*g-1)
            X=(hi-g)//m
            assert X>=0 and gcd(m,Z)==1
            aa=g*pow(m,-1,Z)%Z
            yield [side,g,X,aa]
            g+=(X+1)*m


def discover_inputs():
    a=exterior(h=14,mitm=True,details=True)
    assert a['scope']==[18,14,P,2,Q,2] and not a['closed_exterior']
    assert [z['source'] for z in a['sources']]==[0,1,2]
    assert a['sources'][0]['closed'] and a['sources'][2]['closed']
    s=a['sources'][1]['scan']; assert s['index']==19 and not any(s[k] for k in ('guarded','hit_guard','divisors'))
    wide=s['wide']; assert len(wide)==s['oversize']==92
    return a,wide


def certify(wide,package):
    assert __debug__
    digest=sha256(json.dumps(wide,separators=(',',':')).encode()).hexdigest()
    assert package['wide_sha256']==digest and len(package['classes'])==len(wide)
    left=[]; counts=dict(bands=0,polynomials=0,trivial=0,root_candidates=0,divisors=0)
    for i,(w,certs) in enumerate(zip(wide,package['classes'])):
        e,v,res,lo,hi,Z,m,L,U,C,V,N,K=w
        ss=list(bands(w)); assert len(certs)==len(ss)
        for j,((side,g,X,a),f) in enumerate(zip(ss,certs)):
            counts['bands']+=1
            if X==0:
                assert f is None
                counts['trivial']+=1
                ys=[0]
            elif f is None:
                left.append([i,j,'missing polynomial']);continue
            else:
                assert len(f)==3 and any(f) and all(type(z) is int for z in f)
                c,b,k=f
                assert (c-b*a+k*a*a)%Z==0
                assert abs(c)+abs(b)*X+abs(k)*X*X<g
                ys=roots(k,b,c)
                counts['polynomials']+=1
            for y in ys:
                if not 0<=y<=X:continue
                counts['root_candidates']+=1
                fct=g+m*y
                if Z%fct:continue
                q=fct if side==0 else Z//fct
                if lo<=q<=hi and q%m==res:
                    counts['divisors']+=1; left.append([i,j,'divisor',q])
    return dict(wide_classes=len(wide),wide_sha256=digest,checked=counts,remaining=left)


def run():
    r,wide=discover_inputs()
    package=json.loads((HERE/'H14LatticePolys.json').read_bytes())
    z=certify(wide,package)
    return dict(scope=r['scope'],role='exterior_unnamed_linear_euler',**z,closed_exterior=not z['remaining'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('--check',action='store_true'); z=ap.parse_args()
    out=run()
    if z.check:assert out==json.loads((HERE/'H14LatticeReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
