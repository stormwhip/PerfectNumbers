"""Integer max-plus valuation-capacity reserve on real (19,30) fixed-Euler cells."""
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Survey import O,R,residual,floor,hints,state
from PairedPrice import losses


def columns(rows, targets, D, out, budget, owners):
    opt={}
    for r in owners:
        c=R.C.valuation(D,r); assert c>0 and O.owner_registry()(r)
        vals={}
        for e in range(c+c%2,budget.bit_length()+c+1,2):
            if r**(e-c)>budget:break
            sig=R.C.sigma(r,e)
            if any(R.C.valuation(sig,p)+R.C.valuation(out,p)>a for p,a in rows.items()):continue
            key=tuple(R.C.valuation(sig,p) for p in targets)
            cost=Fraction(r**e,prod(p**(2*j) for p,j in zip(targets,key) if p!=19))
            vals[key]=min(vals.get(key,cost),cost)
        if not vals:return None
        opt[r]=vals
    return opt


def bound(rows, extra=(), ledger=True, detail=False):
    assert sum(e%2 for e in rows.values())==1
    X,out,D=state(rows); p,t=tuple(rows)[1:3]
    caps=tuple(rows[q]-R.C.valuation(out,q) for q in rows)
    ts=tuple(rows) if ledger else (p,t)
    # The target 19 is a capacity axis only: no price is charged for its supply.
    cost_by=columns(rows, ts, D, out, R.B//(X*D), sorted(set(r for r in (*O.primes(3000),*hints(D),*extra) if D%r==0)))
    if cost_by is None:return None
    cap=R.B//X; g,k=caps[1:3]; Y=p**g*t**k
    rs=losses(p,t,g,k,cap,tuple(set(rows)|set(cost_by)),True)[0]
    base=prod(min(choices.values()) for choices in cost_by.values())
    if not ledger:return Fraction(X*Y*Y,rs)*base
    keys={(0,)*len(caps): Fraction(1)}
    for choices in cost_by.values():
        follow={}
        for a,ax in keys.items():
            for b,bx in choices.items():
                c=tuple(i+j for i,j in zip(a,b))
                if any(i>j for i,j in zip(c,caps)):continue
                v=ax*bx
                follow[c]=min(follow.get(c,v),v)
        if not follow:return None
        keys=follow
    ans=Fraction(X*Y*Y,rs)*min(keys.values()); old=Fraction(X*Y*Y,rs)*base
    assert ans>=old
    return old,ans, [len(v) for v in cost_by.values()] if detail else None

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    for f,h in residual():
        if h%2==0:continue
        a={19:30,R.T:f,R.SECOND[f]:h}
        v=bound(a,detail=True)
        print(f,h, None if v is None else [floor(v[0]),floor(v[1]),v[2]],flush=True)
