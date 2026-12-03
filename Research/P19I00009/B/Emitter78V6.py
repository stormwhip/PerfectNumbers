"""Exhaust single-representative exterior-emitter classes for exact h78 v6."""
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product
import json
from math import gcd, prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import E,O,R,registry,seed
from Emitter78 import HINTS,T,S,divisors,part,parity_floor
from Check78V68 import check
from LargeOrder import lift
from PairedPrice import losses,root

@cache
def residues(p,a,e):
    if not a:return (0,)
    ds=[d for d in divisors(e+1)[1:] if (p-1)%d==0]
    return tuple(r for d in ds for r in lift(p,d,a))


def run():
    base=check(6)['details']
    reg=registry(); O.owner_registry=lambda:reg
    rows={**seed(78),854308671269:6}
    X,out,D=E.state(rows); cap=R.B//X
    named={p:R.C.valuation(D,p) for p in sorted(set(O.primes(3000))|set(HINTS)) if D%p==0}
    assert all(reg(p) for p in named)
    minima={};extras={}
    g,k=base['gaps'];tp=[T**i for i in range(g+1)];sp=[S**u for u in range(k+1)]
    for p,c in named.items():
        vals=[]
        for e in range(c+c%2,cap.bit_length()+1,2):
            extra=p**(e-c)
            if extra>cap//D:break
            z=R.C.sigma(p,e)
            if any(R.C.valuation(z,q)+R.C.valuation(out,q)>h for q,h in rows.items()):continue
            vals.append((Fraction(p**e,(T**R.C.valuation(z,T)*S**R.C.valuation(z,S))**2),extra))
        assert vals
        minima[p]=min(v for v,_ in vals);extras[p]=min(a for _,a in vals)
    D0=D//prod(p**c for p,c in named.items());blocks=[]
    for p,e in rows.items():
        for d in divisors(e+1)[1:]:
            z=gcd(part(p,d),D0)
            if z>1:blocks.append((p,d,z,parity_floor(z)))
    assert prod(z for _,_,z,_ in blocks)==D0
    assert all(gcd(z,w)==1 for j,(_,_,z,_) in enumerate(blocks) for _,_,w,_ in blocks[j+1:])
    assert all(Z%p for _,_,Z,_ in blocks for p in (2,*O.primes(3000)))
    assert all(Z%d for _,d,Z,_ in blocks)
    E0=X*(D//D0)*prod(extras.values()); F=prod(f for _,_,_,f in blocks)
    Qcap=R.B//(E0*D0*F)
    L=losses(T,S,g,k,cap,tuple(set(rows)|named.keys()),False)[0]
    raw=Fraction(X*(tp[-1]*sp[-1])**2*prod(minima.values()),L)
    summaries={str((p,d)):Counter() for p,d,_,_ in blocks}; survivors=[]
    envelopes={}
    for j,v in product(range(g+1),range(k+1)):
        M=tp[j]*sp[v]; q0=max(5,2*M-1)
        if q0>min(Qcap,int(R.B*M*M/raw)):continue
        Hlo=2*q0*q0*raw/(3*R.B*M*M)
        for p,d,Z,f in blocks:
            c0=summaries[str((p,d))]
            U=R.B//(E0*(D0//Z)*(F//f)); qW=U//q0
            for i,u in product(range(g-j+1),range(k-v+1)):
                A,B=tp[i],sp[u]; H=A*B
                if H<Hlo or 2*q0*q0*H>=3*U:continue
                c0['pairs']+=1
                assert 2*q0*H>3*Z and qW//Z<H
                key=(p,d,Z,i,u,U)
                envelopes[key]=min(q0,envelopes.get(key,q0))
    for (p,d,Z,i,u,U),q0 in sorted(envelopes.items()):
        c0=summaries[str((p,d))];c0['merged_returns']+=1
        A,B=tp[i],sp[u];H=A*B;qW=U//q0
        lim=qW//Z
        assert lim<H
        if lim<3001:continue
        inv=pow(A,-1,B) if B>1 else 0
        for e in range(2,qW.bit_length()+1,2):
            if 3001**e>qW:break
            lo=max(3001,root(2*q0*H//3,e)+1)
            hi=min(lim,root(qW,e))
            if lo>hi:continue
            vpow=1;cmax=0
            while vpow*lo<=Z:vpow*=lo;cmax+=1
            if e>cmax:hi=min(hi,root(lim,e-cmax))
            if lo>hi:continue
            assert hi<H and min(T,S)>e+1
            rs=residues(T,i,e);ss=residues(S,u,e)
            c0['height_shapes']+=1; c0['crt_classes']+=len(rs)*len(ss)
            for x,y in product(rs,ss):
                r=x+A*((y-x)*inv%B) if B>1 else x
                if lo<=r<=hi and r%2 and r%d==1:
                    c0['interval_hits']+=1
                    if Z%r==0:survivors.append((p,d,i,u,e,r))
    for key,b in base['block_pairs'].items():assert summaries[key]['pairs']==b
    return {'closed':not survivors,'blocks':summaries,'survivors':survivors}


if __name__=='__main__':
    assert __debug__
    z=run();print(json.dumps(z),flush=True)
    if '--check' in sys.argv:
        assert z['closed']
        assert list(z['blocks'].values())==[
            {'pairs':13582,'merged_returns':325,'height_shapes':29546,'crt_classes':740954},
            {'pairs':8797,'merged_returns':250,'height_shapes':21411,'crt_classes':546748},{}]
