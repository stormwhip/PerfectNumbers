"""Exact anonymous rebate cap after reserving compulsory named top-ups.

The anonymous row is never one of the named primes. Thus all named least
compatible increments can be reserved even when an anonymous row spends its own
peeled compulsory block. The lower bound allows one named Euler prime when none
has yet been fixed; the alternative no-named-Euler case is also included.
"""
from fractions import Fraction
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import E,O,R
from Roles import peeled
from Carrier import parity
import ManyTargets as V
import TightBank


def cost(rows,targets,hints=(),*,details=False):
    assert details and __debug__
    X,out,D=E.state(rows); cap=R.B//X; ext=cap//D
    gaps=[rows[p]-R.C.valuation(out,p) for p in targets]
    assert len(set(targets))==len(targets) and min(targets)>cap.bit_length()+1 and min(gaps)>=0
    has=any(e%2 for e in rows.values());degree=2*len(targets)
    owners={r:R.C.valuation(D,r) for r in set(O.primes(3000))|set(hints) if D%r==0}
    assert all(O.owner_registry()(r) for r in owners)
    blocks=peeled(rows,D,owners)
    if blocks is None:return TightBank.cost(rows,targets,hints,details=True)
    # Reserve ordinary parity on all blocks except those that may house
    # the present anonymous row or the single possible Euler prime.
    from math import gcd
    if any(gcd(z,2*d)!=1 for _,d,z in blocks):return TightBank.cost(rows,targets,hints,details=True)
    blocks=tuple((z,parity(z,2*d)) for _,d,z in blocks)
    parity_mass=prod(p for _,p in blocks)
    reserved={}

    for eu in ((False,) if has else (False,True)):
        largest=1
        for j,(z,p) in enumerate(blocks):
            outside=max([1,*[f for k,(_,f) in enumerate(blocks) if k!=j]]) if not (has or eu) else 1
            largest=max(largest,z*p*outside)
        if not (has or eu):largest=max(largest,max([1,*[p for _,p in blocks]]))
        whole=D*parity_mass
        assert whole%largest==0
        reserved[eu]=whole//largest
    regular={};special={};ordinary_mass={};euler_mass={}
    for r,c in owners.items():
        for e in range(c,cap.bit_length()+1):
            lift=r**(e-c)
            if lift>ext:break
            if e%2 and (has or r%4!=1 or e%4!=1):continue
            x=V.ratio(r,e,targets,gaps,rows,out)
            if x is None:continue
            bank,mass=(special,euler_mass) if e%2 else (regular,ordinary_mass)
            bank[r]=min(bank.get(r,x),x);mass[r]=min(mass.get(r,lift),lift)
        if r not in regular:return None
    mass=prod(ordinary_mass.values());min_mass=min([mass,*[mass//ordinary_mass[r]*a for r,a in euler_mass.items()]])
    assert min_mass>0
    excluded=set(rows)|set(owners);loss={};nl=Fraction(1)
    for eu in ((False,) if has else (False,True)):
        # If the particular anonymous row is Euler, every named prime is ordinary.
        paid=mass if eu else min_mass
        anon=cap//(reserved[eu]*paid)
        if anon<9:continue
        lo,step=(5,4) if eu else (2,2)
        small={e:V.small_rows(targets,gaps,e,anon) for e in range(lo,degree,step)}
        high=set().union(*(V.high(p,g,anon,degree,eu) for p,g in zip(targets,gaps)))
        for r in (high|set().union(*small.values()))-excluded:
            if eu and r%4!=1:continue
            c=R.C.valuation(D,r)
            room=min(anon,cap//((D//r**c)*paid))
            for e in range(lo,room.bit_length()+1,step):
                if r**e>room:break
                if e<degree and r not in small[e]:continue
                if e>=degree and r not in high:continue
                v=V.ratio(r,e,targets,gaps,rows,out)
                if v is None or v>=1:continue
                if eu:nl=max(nl,1/v)
                else:loss[r]=max(loss.get(r,1),1/v)
    Y=prod(p**g for p,g in zip(targets,gaps))
    raw=Fraction(X*Y**2)*prod(regular.values())/prod(loss.values())
    worst=max([nl,*[regular[r]/s for r,s in special.items()]])
    return raw,worst,regular,loss,gaps
