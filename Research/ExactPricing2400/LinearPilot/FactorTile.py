"""Exact finite CHGN tile for unknown r with r^11|A; SymPy LLL discovery only."""
from argparse import ArgumentParser
from math import comb,gcd
from time import perf_counter
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import json

A=(31**269-1)//(30*3229)
RMIN=59948425031894101481155956305342
STEP=538
DELTA=11


def basis(lo,hi,n,m):
    if not (DELTA*m<n and 0<lo<=hi and gcd(STEP,A)==1):raise ValueError('invalid lattice')
    a=1+STEP*((lo+STEP-2)//STEP)
    if a>hi:raise ValueError('empty tile')
    top=(hi-a)//STEP
    X=max(1,top)
    # Monic x+a/STEP mod A; (x+constant)^11 thus vanishes mod r^11.
    b=a*pow(STEP,-1,A)%A
    det=A**(DELTA*m*(m+1)//2)*X**(n*(n-1)//2)
    target=lo**(DELTA*m)
    if det<=0 or target<=0 or (STEP*pow(STEP,-1,A))%A!=1:
        raise ArithmeticError('invalid exact determinant or modular denominator')
    if n**(2*n)*2**(n*(n-1))*det**4>=target**(4*n):raise ValueError('determinant does not guarantee first-vector HG norm')
    rows=[]
    xp=[X**j for j in range(n)]
    for k in range(n):
        j=min(k//DELTA,m);d=DELTA*j;shift=k-d
        modulus=A**j
        z=[0]*n
        for i in range(d+1):
            col=i+shift
            z[col]=A**(m-j)*(comb(d,i)*pow(b,d-i,modulus)%modulus if j else 1)*xp[col]
        if z[k]<=0:raise ArithmeticError('bad triangular coefficient')
        rows.append(z)
    return a,top,X,target,rows


def solve(lo,hi,n,m):
    a,top,X,target,rows=basis(lo,hi,n,m)
    print('exact determinant preflight PASS',lo,hi,n,m,'index cap',top,flush=True)
    from sympy.polys.matrices import DomainMatrix
    from sympy.polys.domains import ZZ
    from sympy import Poly,Symbol
    ring=DomainMatrix.from_list(rows,ZZ)
    t=perf_counter()
    reduced,transform=ring.lll_transform()
    print('exact LLL seconds',perf_counter()-t,flush=True)
    x=Symbol('x')
    for i,(row,trow) in enumerate(zip(reduced.to_list(),transform.to_list())):
        v=[int(z) for z in row];w=[int(z) for z in trow]
        if not 0<sum(abs(z) for z in v)<target:continue
        if v!=[sum(w[k]*rows[k][j] for k in range(n)) for j in range(n)]:raise ArithmeticError('bad vector identity')
        if any(z%X**j for j,z in enumerate(v)):raise ArithmeticError('bad scale cancellation')
        roots=Poly.from_list([z//X**j for j,z in reversed(list(enumerate(v)))],x).ground_roots()
        inside=[]
        for z in roots:
            if z.q==1 and 0<=z<=top:
                r=a+STEP*int(z); inside.append(r)
                if A%r**DELTA==0:raise ArithmeticError(('actual divisor',r))
        return dict(tile=[lo,hi],dimension=n,m=m,row=i,roots=inside,nonzero=sum(bool(z) for z in v),weights=w)
    raise ArithmeticError('no finite HG vector meets actual norm bound')


def verify(path):
    raw=json.loads(path.read_bytes())
    lo,hi=raw['tile'];n=raw['dimension'];m=raw['m']; w=raw['weights']
    if any(type(z) is not int for z in (lo,hi,n,m,*w)) or (lo,hi,n,m)!=(RMIN,RMIN+10**16-1,20,1) or len(w)!=n:
        raise ValueError('certificate outside the claimed tile')
    a,top,X,target,rows=basis(lo,hi,n,m)
    v=[sum(w[k]*rows[k][j] for k in range(n)) for j in range(n)]
    norm=sum(abs(z) for z in v)
    if not 0<norm<target or any(z%X**j for j,z in enumerate(v)):
        raise ValueError('bad scaled polynomial or insufficient norm')
    h=Path(__file__).resolve().parents[2]/'CHGN2400'/'Verify.py'
    spec=spec_from_file_location('frozen_roots',h)
    roots=module_from_spec(spec);spec.loader.exec_module(roots)
    poly=[z//X**j for j,z in enumerate(v)]
    integers=[a+STEP*x for x in roots.integer_roots(poly,0,top)]
    if integers!=raw['roots'] or any(A%r**DELTA==0 for r in integers):
        raise ValueError('integer root mismatch or real divisor')
    return dict(tile=[lo,hi],dimension=n,m=m,index_cap=top,roots=integers,
                norm_bits=norm.bit_length(),target_bits=target.bit_length(),nonzero=sum(bool(z) for z in v))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--discover',action='store_true')
    p.add_argument('--certificate',type=Path,default=Path(__file__).with_name('FactorTileCertificate.json'))
    a=p.parse_args()
    if a.discover:
        result=solve(RMIN,RMIN+10**16-1,20,1)
        with a.certificate.open('x',encoding='ascii') as out:out.write(json.dumps(result,indent=1)+'\n')
    else:print('PASS exact finite tile',verify(a.certificate),flush=True)
