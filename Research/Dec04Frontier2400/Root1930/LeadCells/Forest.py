"""Recursive exact ordinary-row pricing on a certified, globally vertex-disjoint forest."""
import sys,json
from pathlib import Path
from fractions import Fraction
from functools import cache
from math import prod
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ExactState import R,O,B,state

def verify(packet):
    assert __debug__;f,h=packet['cell'];rows={19:30,R.T:f,R.SECOND[f]:h};X,out,D=state(rows);assert sum(e%2 for e in rows.values())==1
    p,t=R.T,R.SECOND[f];cap=B//X;g=f-R.C.valuation(out,p);k=h-R.C.valuation(out,t);assert min(p,t)>cap.bit_length()+1
    roots=list(map(int,packet['parents']));assert roots and len(set(roots))==len(roots) and all(D%r==0 for r in roots)
    edges={int(r):list(map(int,v)) for r,v in packet['edges'].items()};seen=set(rows)
    def inspect(r):
        assert r not in seen and O.owner_registry()(r);seen.add(r)
        for s in edges.get(r,[]):inspect(s)
    for r in roots:inspect(r)
    assert set(edges)<=seen-set(rows);rootset=set(roots)
    @cache
    def value(r):
        c=R.C.valuation(D,r) if r in rootset else 1;assert c>0;upper=cap//D*r**c if r in rootset else cap;best=None;a=c+c%2;u=r**a
        while u<=upper:
            z=(r*u-1)//(r-1)
            if all(R.C.valuation(out,q)+R.C.valuation(z,q)<=b for q,b in rows.items()):
                m=p**R.C.valuation(z,p)*t**R.C.valuation(z,t);v=Fraction(u,m*m)
                if r not in rootset:v=max(1,v)
                for s in edges.get(r,()):
                    if z%s:continue
                    sub=value(s)
                    if sub is None:break  # No affordable exponent for this forced child.
                    v*=sub
                else:best=v if best is None else min(best,v)
            a+=2;u*=r*r
        return best
    loss=O.losses(p,t,g,k,cap,tuple(set(rows)|rootset),True)[0];vals=[value(r) for r in roots];
    if None in vals:return 'an entire root is impossible'
    bound=Fraction(X*(p**g*t**k)**2,loss)*prod(vals);assert bound>B;return len(str(bound.numerator//bound.denominator))-1
if __name__=='__main__':
    cases=sorted((H/'Forest').glob('*.json'));assert cases
    for path in cases:
        z=json.loads(path.read_bytes());print('PASS',z['cell'],verify(z),flush=True)
