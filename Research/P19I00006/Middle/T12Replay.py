"""Cold replay exact satellite exclusions within the still-open t=12 fiber."""
import argparse
import gzip
import json
from fractions import Fraction
from functools import cache
from hashlib import sha256
from math import gcd, prod
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

H=Path(__file__).resolve().parent
R=H.parents[1]
sys.path[:0]=[str(H),str(R/'ProofTreeV22'),str(R/'Nov25/Compose')]
from BigPrime import prime64, certify_ecpp, load_registry
from T12Math import initial, Q, B, ROOTS, sigma
import Compose as C


def authenticate(d):
    stock=load_registry(R/'Dec04Frontier2400/LowKeys/Registry.json')
    assert set(d['ec']).isdisjoint(d['pock'])
    @cache
    def prime(n):
        assert type(n) is int and n>=2
        if n<2**64: return prime64(n)
        if n==Q: return stock(n)
        k=str(n)
        if k in d['ec']: return certify_ecpp(n,d['ec'][k])
        F=1
        seen=set()
        for p,e,a in d['pock'][k]:
            assert 2<=p<n and p not in seen and 1<=e<=n.bit_length() and 1<a<n and prime(p)
            assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1
            seen.add(p)
            F*=p**e
        return (n-1)%F==0 and F*F>n
    return prime


def domain(X,D,p):
    out=[]
    e=1
    assert D%p==0 and D%p**2!=0
    while X*(D//p)*p**e<=B:
        if e%2==0 or e%4==p%4==1:
            x=X*p**e
            s=Q*D*sigma(p,e)
            o=s//(1+e%2)
            if (s<=2*x and all(o%z**(f+1)!=0 for z,f in ((19,18),(Q,12),(p,e)))
                    and x*(o//gcd(x,o))<=B):
                out.append(e)
        e+=1
    return out,e


def one(path,X,D,split,off,check):
    d=json.loads(gzip.decompress(path.read_bytes()))
    assert set(d)=={'t','axis','e','roots','edges','bad','ec','pock','head'}
    assert (d['t'],d['axis'],d['e'])==(12,split,off)
    p,e=split,off
    assert e in domain(X,D,p)[0]
    rows=[(19,18),(Q,12),(p,e)]
    prime=authenticate(d)
    assert all(prime(z) for z,_ in rows)
    roots,edges,bad,head=(d[k] for k in ('roots','edges','bad','head'))
    s=C.State(rows,absent=bad)
    assert not s.conflict and s.bad==tuple(bad)
    raw=sigma(Q,12)*Q*sigma(p,e)//(1+e%2)
    for z,_ in rows:
        while raw%z==0:
            raw//=z
    assert s.D==raw and s.X==prod(z**f for z,f in rows)
    def minexp(z,c):
        a=c+c%2
        return min(a,c+(1-c)%4) if not s.fixed_euler and z%4==1 else a
    j=prod(Fraction(sigma(z,f),z**f) for z,f in rows)
    for z in roots:
        assert prime(z) and s.D%z==0
        f=minexp(z,C.valuation(s.D,z))
        j*=Fraction(sigma(z,f),z**f)
    assert len(set(bad))==len(bad)
    for z in bad:
        f=minexp(z,1)
        assert prime(z) and z not in s.rows and z not in roots and j*Fraction(sigma(z,f),z**f)>2
    C.validate_forest(s,roots,edges,head,prime)
    pp=dict(edges)
    assert len(pp)==len(edges) and len(set(roots))==len(roots) and set(roots).isdisjoint(pp)
    for z in set(roots)|set(pp):
        assert prime(z) and z not in {2,*s.rows,*bad} and (z in roots or s.D%z)
        seen=set()
        while z not in roots:
            assert z not in seen
            seen.add(z)
            z=pp[z]
    u,_=C.Forest(s,roots,edges,head).lower()
    v=check.independent_forest(s,roots,edges)
    assert u>B and v>B
    print(json.dumps(dict(t=12,axis=p,exponent=e,status='PROVED',whole_fiber=False,
                          roots=len(roots),edges=len(edges),compose_bits=u.bit_length(),
                          sha256=sha256(path.read_bytes()).hexdigest())),flush=True)


def main():
    assert __debug__
    X,D,Y=initial()
    top={p:domain(X,D,p) for p in ROOTS}
    print(json.dumps(dict(t=12, whole_fiber=False, exact_axis_domains=top)),flush=True)
    checker=SimpleNamespace(**runpy.run_path(str(H.parent/'Small/Replay.py')))
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--only', nargs=2, type=int, metavar=('P','E'))
    opts=a.parse_args()
    axis=240943431511667
    assert top[axis][0]==list(range(2,63,2))
    expected={(53,5),(1536238159,18)} | {(axis,e) for e in top[axis][0]}
    if opts.only:
        chosen={tuple(opts.only)}
        assert chosen<=expected
    else:
        chosen=expected
    for p,e in sorted(chosen):
        one(H/f'T12-{p}-{e}.json.gz',X,D,p,e,checker)
    if not opts.only:
        checked={e for r,e in chosen if r==axis}
        assert checked==set(top[axis][0])
        print(json.dumps(dict(t=12,status='PROVED',whole_fiber=True,exact_axis=axis,
                              covered_exponents=sorted(checked),open_exponents=[])),flush=True)


if __name__=='__main__':
    main()
