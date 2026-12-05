"""Fit optional underpriced rows into an exact integer abundance reserve."""
from fractions import Fraction
from math import prod


def costs(P,fixed,parity,scale=10**10):
    ar={**fixed,**parity}
    x=prod(p**e for p,e in ar.items())
    z=prod(P.R.C.sigma(p,e) for p,e in ar.items())
    assert z<=2*x
    # If product (1+c_i) <= 2x/z then sum c_i <= 2x/z-1.
    # Use c_i >= 1/p for any optional source p in the state.
    return scale*(2*x-z)//z, lambda p: scale//p


def pareto(rows, J,A,C,charge,T,L):
    # Preserve the exact Pareto frontier on (j,a,abundance use).
    # At equal (j,a), every normalized denominator is identical.
    dj=[T**(4*j) for j in range(J+1)]; da=[L**(4*a) for a in range(A+1)]
    states={(0,0):[(0,1)]}
    for p,col in rows:
        b=charge(p)
        if not col or b>C:continue
        nxt={k:dict(cps) for k,cps in states.items()}
        for (j,a),w in col.items():
            m=w*dj[j]*da[a]; assert m.denominator==1
            for (s,t),cps in states.items():
                if s+j>J or t+a>A:continue
                d=nxt.setdefault((s+j,t+a),{})
                for c,y in cps:
                    if c+b<=C:
                        k=c+b; v=y*m.numerator
                        if k not in d or v<d[k]:d[k]=v
        states={}
        for key,d in nxt.items():
            cur=None; edges=[]
            for c,v in sorted(d.items()):
                if cur is None or v<cur:edges.append((c,v));cur=v
            if edges:states[key]=edges
    return {(j,a):Fraction(path[-1][1],dj[j]*da[a]) for (j,a),path in states.items()}
