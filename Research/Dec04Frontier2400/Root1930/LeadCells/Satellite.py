"""Named second-generation costs, with disjoint satellite ownership. Euler fixed in this packet."""
from fractions import Fraction
from functools import cache
from math import prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ExactState import O,R,B,state

def verify(packet):
    assert __debug__; f,h=packet['cell'];rows={19:30,R.T:f,R.SECOND[f]:h};X,out,D=state(rows);assert sum(a%2 for a in rows.values())==1
    p,t=R.T,R.SECOND[f];cap=B//X;ext=cap//D;g=f-R.C.valuation(out,p);k=h-R.C.valuation(out,t);assert min(p,t)>cap.bit_length()+1
    def feasible(s,a,z):return all(R.C.valuation(out,r)+R.C.valuation(z,r)<=b for r,b in rows.items())
    def price(s,a,z):return Fraction(s**a,(p**R.C.valuation(z,p)*t**R.C.valuation(z,t))**2)
    @cache
    def book(s,c,limit):
        entries=[];a=c+c%2;u=s**a
        while u<=limit:
            z=(s*u-1)//(s-1)
            if feasible(s,a,z):entries.append((a,z,price(s,a,z)))
            a+=2;u*=s*s
        return entries
    get=lambda s:O.owner_registry()(s);parents=sorted(map(int,packet['children']));assert parents and all(D%s==0 and get(s) for s in parents)
    claimed=set(rows)|set(parents);assigned={}
    for r in parents:
        children=list(map(int,packet['children'][str(r)]));assert len(set(children))==len(children) and not claimed.intersection(children) and all(get(s) for s in children);claimed.update(children);assigned[r]=children
    loss=O.losses(p,t,g,k,cap,tuple(set(rows)|set(parents)),True)[0];bank=Fraction(X*(p**g*t**k)**2,loss);tables={}
    for r in parents:
        c=R.C.valuation(D,r);tables[r]=book(r,c,ext*r**c);assert tables[r];
    base={r:min(w for _,_,w in arr) for r,arr in tables.items()};bank*=prod(base.values());premium=Fraction(1)
    for r in parents:
        vals=[]
        for _,z,w in tables[r]:
            u=w/base[r]
            if bank*u>B:continue  # This exponent alone contradicts the assumed budget.
            for s in assigned[r]:
                if z%s:continue
                # The generic ordinary rebate is already charged globally. Additional factor max(1,min r^e/m²) is safe in either sign.
                child=book(s,1,cap);assert child;u*=max(1,min(cost for _,_,cost in child))
            vals.append(u)
        if not vals:return 'all individually excluded'
        premium*=min(vals)
    n=bank*premium;assert n>B;return len(str(n.numerator//n.denominator))-1
if __name__=='__main__':
    for file in sorted((H/'Satellite').glob('F*.json')):
        data=json.loads(file.read_bytes());print('PASS',data['cell'],verify(data),flush=True)
