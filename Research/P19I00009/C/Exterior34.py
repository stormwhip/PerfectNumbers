"""Exact exterior h34 Euler projection with named and anonymous emitter budgets."""
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
from Interior34 import FIX, T, S, HINTS, R, O, ratio_data, parts, losses


def least(z):
    if isqrt(z)**2==z:return 1
    return next((p for p in range(3,10001,2) if R.C.valuation(z,p)%2),10001)


def solve(extra=()):
    assert R.C.sigma(19,30)==T and all(O.owner_registry()(r) for r in FIX)
    X,D,ext,g,k,ordinary,special,opts=ratio_data(FIX,HINTS+tuple(extra))
    assert all(D%r==0 for r in HINTS+tuple(extra))
    blocks=[(i,z) for p,i,z in parts(ordinary,D) if z>1]
    assert [i for i,z in blocks]==([19,5] if extra else [19,5,35])
    lows={r:min(a[1] for a in rows) for r,rows in opts.items()}; E=prod(lows.values())
    odd_bounds={i:least(z) for i,z in blocks}
    A=prod(z for i,z in blocks); Epar=prod(odd_bounds.values()); cap=ext//E
    B=R.B; Y=T**g*S**k
    bank,nl,_,_=losses(T,S,g,k,B//X,tuple(set(FIX)|set(ordinary)),False)
    raw=Fraction(X*Y*Y*prod(ordinary.values()),bank)
    N,DEN=raw.numerator,raw.denominator
    top=max([1,*ordinary.values()]); top=Fraction(top)
    unbooked=B//(X*(D//A)*E)
    # Emitter either touches one anonymous block or none; pay all other blocks.
    budget={i:unbooked//((A//z)*(Epar//odd_bounds[i])) for i,z in blocks}
    budget[0]=unbooked//(A*Epar)
    windows={}; oldwins={}; source_counts={}; namedcoords=[]
    keys={}
    for h in range(g+1):
        for u in range(k+1):keys[h,u]=T**h*S**u
    floor=lambda n:len(str(n))-1
    for j in range(g+1):
        for v in range(k+1):
            M=keys[j,v]; q0=max(3,2*M-1)
            a=(q0+2*M)//(2*M);a+=a%2==0
            while gcd(a,T*S)>1:a+=2
            q0=2*M*a-1
            numerator=B*M*M*DEN
            solo=min(cap,numerator//N)
            old=min(solo,isqrt((3*B*M*Y*top.numerator*DEN)//(2*top.denominator*N)))
            if old<q0:continue
            oldwins[j,v]=old
            anonymous={i:0 for i in budget}
            min_product=2*q0*q0*N; hden=3*numerator
            costs={}
            for i in range(g-j+1):
                for u in range(k-v+1):
                    H=keys[i,u]
                    if H*hden<min_product:continue
                    possible={z:mass for z,mass in budget.items() if 2*q0*q0*H<3*mass}
                    if not possible:break
                    p=isqrt((hden*H)//(2*N))
                    for z,mass in possible.items():
                        w=min(old,p,isqrt((3*mass-1)//(2*H)))
                        if w>=q0:anonymous[z]=max(anonymous[z],w)
            named=0
            for r,table in opts.items():
                rowmax=0
                for (i,u),extra,C,z in table:
                    if i+j>g or u+v>k:continue
                    # All anonymous blocks are disjoint from a named emitter
                    # and q, hence fully pay their parity top-ups too.
                    rmin=ordinary[r]
                    q=min(old,ext//(E//lows[r]*extra*Epar),
                          (numerator*rmin.numerator*z.denominator)//(N*rmin.denominator*z.numerator),C//((-C)%M or M))
                    if q>=q0:rowmax=max(rowmax,q)
                if rowmax:
                    costs[r]=rowmax; named=max(named,rowmax)
            def interval(q):
                b=(q+1)//(2*M); b-=b%2==0
                while a<=b and gcd(b,T*S)>1:b-=2
                return (a,b) if b>=a else None
            for tag,q in {**anonymous,**{str(r):q for r,q in costs.items()}}.items():
                if interval(q) is not None:source_counts[tag]=source_counts.get(tag,0)+1
            if interval(named) is not None:namedcoords.append([j,v])
            hi=max([named,*anonymous.values()]); w=interval(hi)
            if w is not None:windows[j,v]=[*map(str,w),[i for i,q in anonymous.items() if interval(q) is not None],[r for r,q in costs.items() if interval(q) is not None]]
    return dict(cell=[18,34],floor_named_nonlinear=floor(int(raw/max([1,nl,*[ordinary[r]/z for r,z in special.items()]]))),
                floor_ext=floor(ext),blocks=[[i,floor(z),odd_bounds[i]] for i,z in blocks],
                old=len(oldwins),remaining=len(windows),source_counts=source_counts,named=namedcoords,
                excluded=[list(k) for k in sorted(oldwins.keys()-windows.keys())],
                windows=[[j,v,*w] for (j,v),w in sorted(windows.items())])

if __name__=='__main__':
    assert __debug__
    sys.set_int_max_str_digits(0)
    if '--factored' in sys.argv:
        from H34FactorScout import authenticate
        factors,reg=authenticate(); inherited=O.owner_registry()
        O.owner_registry=lambda: (lambda p: inherited(p) or reg(p))
        z=solve(factors); receipt='Exterior34FactoredReceipt.json'
    else:z=solve(); receipt='Exterior34Receipt.json'
    if '--check' in sys.argv:assert json.loads(json.dumps(z))==json.loads((C/receipt).read_bytes())
    print(json.dumps(z,indent=2))
