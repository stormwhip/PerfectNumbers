"""Fast bounded analytic transfer on h70 exact owner heights 14 and 16."""
from bisect import bisect_left,bisect_right
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from functools import cache
from math import gcd,lcm,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE,E,O,R,registry,seed
from Emitter78 import HINTS,S,T,crt,divisors,parity_floor,part
from H70 import EXTRA
from LargeOrder import lift
from PairedPrice import losses,root


def evaluate(a, extra=(), exact=None, prime_files=(), *, height=70):
    assert __debug__ and (height==70 and a in (10,12,14,16) or height==72 and 1<=a<=56)
    rg=registry(prime_files);rows={**seed(height),BASE[1]:a}
    if exact is not None:
        p,h=exact
        assert p not in rows
        rows[p]=h
    saved=O.owner_registry;O.owner_registry=lambda:rg
    try:
        X,out,D=E.state(rows)
    finally:
        O.owner_registry=saved
    Xcap=R.B//X
    assert min(T,S)>Xcap.bit_length()+1
    fixed=any(e%2 for e in rows.values())
    refreshed=(3061,3691,367831) if a==14 else ()
    assert all(rg(p) and D%p==0 for p in refreshed)
    names={p:R.C.valuation(D,p) for p in set(O.primes(3000))|set(HINTS)|set(EXTRA)|set(refreshed)|set(extra) if D%p==0}
    assert all(rg(p) for p in names)
    g,k=(rows[p]-R.C.valuation(out,p) for p in (T,S))
    tp=[T**i for i in range(g+1)];sp=[S**u for u in range(k+1)]
    base_costs={};extras={};opts={};odd={}
    for p,c in names.items():
        normal=[];special=[]
        for e in range(c,Xcap.bit_length()+1):
            extra=p**(e-c)
            if extra>Xcap//D:break
            if e%2 and not(e%4==p%4==1):continue
            z=R.C.sigma(p,e)
            if any(R.C.valuation(z,q)+R.C.valuation(out,q)>h for q,h in rows.items()):continue
            i,u=R.C.valuation(z,T),R.C.valuation(z,S)
            price=Fraction(p**e,(tp[i]*sp[u])**2)
            (special if e%2 else normal).append((i,u,extra,z,price))
        assert normal
        base_costs[p]=min(x[-1] for x in normal);extras[p]=min(x[2] for x in normal)
        opts[p]=normal;odd[p]=special
    unknown=D//prod(p**c for p,c in names.items());blocks=[]
    for p,e in rows.items():
        for d in divisors(e+1)[1:]:
            Z=gcd(part(p,d),unknown)
            if Z>1:blocks.append((p,d,Z,parity_floor(Z)))
    assert prod(Z for _,_,Z,_ in blocks)==unknown
    assert all(gcd(Z,W)==1 for i,(_,_,Z,_) in enumerate(blocks) for _,_,W,_ in blocks[i+1:])
    rebates,valid_nonlinear,_,_=losses(T,S,g,k,Xcap,tuple(set(rows)|names.keys()),fixed)
    raw=Fraction(X*(tp[-1]*sp[-1])**2*prod(base_costs.values()),rebates)
    if fixed:
        return dict(height=a,exact=exact,gaps=[g,k],fixed_euler=True,closed=raw>R.B),(blocks,[],[])
    named_euler=sum(raw*recs[-1]<=R.B*base_costs[p] for p in names for recs in odd[p])
    topup=prod(extras.values());parity=prod(f for _,_,_,f in blocks)
    kept=X*(D//unknown)*topup;extcap=R.B//(kept*unknown*parity)
    caps=[R.B//(kept*(unknown//Z)*(parity//f)) for _,_,Z,f in blocks]
    counts=Counter();carrier=[Counter() for _ in blocks];interior=[];envelopes=[{} for _ in blocks]
    # Sort a one-dimensional slice by its S valuation. The strict upper
    # and weak lower powers reduce to an exact integer bisect interval.
    for j,v in product(range(g+1),range(k+1)):
        M=tp[j]*sp[v];q0=max(5,2*M-1);cap=int(R.B*M*M/raw)
        if q0>cap:continue
        for p,d,Z,_ in blocks:
            A=lcm(4,d);L=lcm(M,A)
            qr=crt(-1,M,1,A);cr=crt(-Z,M,Z,A)
            if qr is not None and cr is not None:
                qmin=qr+max(0,(q0-qr+L-1)//L)*L
                if qmin<=cap and qmin*(cr or L)<=Z:interior.append((j,v,p,d))
            if any(q%4==1 and rg(q) and Z%q==0 and D%(q*q)!=0 and (q+1)%M==0 and q<=cap for q in divisors(d)[1:]):
                interior.append((j,v,p,d))
        if q0>extcap:continue
        counts['exterior']+=1
        if any(i+j<=g and u+v<=k and q0<=min(R.B//(X*D*parity*(topup//extras[p])*x),int(R.B*M*M*base_costs[p]/(raw*val)),z//((-z)%M or M)) for p,recs in opts.items() for i,u,x,z,val in recs):
            counts['named_exterior']+=1
        den=2*q0*q0
        l=Fraction(den)*raw/(3*R.B*M*M)
        hlo=(l.numerator+l.denominator-1)//l.denominator
        free=(3*extcap-1)//den
        carrier_hi=[(3*U-1)//den for U in caps]
        if hlo>max(free,*carrier_hi):continue
        for i in range(g-j+1):
            A=tp[i];u0=bisect_left(sp,(hlo+A-1)//A,0,k-v+1)
            if u0>k-v:continue
            counts['free_pairs']+=max(0,bisect_right(sp,free//A,0,k-v+1)-u0)
            for b,hi in enumerate(carrier_hi):
                u1=bisect_right(sp,hi//A,0,k-v+1)
                if u1<=u0:continue
                carrier[b]['pairs']+=u1-u0
                for u in range(u0,u1):
                    H=A*sp[u];Z=blocks[b][2];U=caps[b]
                    carrier[b]['single']+=2*q0*H>3*Z and U//q0//Z<H
                    envelopes[b][i,u]=min(q0,envelopes[b].get((i,u),q0))
    result=dict(height=a,exact=exact,gaps=[g,k],block_floors=[len(str(Z))-1 for _,_,Z,_ in blocks],parity=[f for _,_,_,f in blocks],
                nonlinear=raw>R.B*valid_nonlinear,named_euler=named_euler,interior=interior,counts=dict(counts),
                carrier=[{**s,'merged':len(env)} for s,env in zip(carrier,envelopes)])
    result['closed']=result['nonlinear'] and not (named_euler or interior or counts['named_exterior'] or counts['free_pairs'] or any(envelopes))
    return result,(blocks,caps,envelopes)

@cache
def lifts(p,a,e):
    if not a:return (0,)
    assert p>e+1
    return tuple(r for d in divisors(e+1)[1:] if (p-1)%d==0 for r in lift(p,d,a))


def close16(z,aux):
    assert z['height']==16 and z['nonlinear'] and not(z['named_euler'] or z['interior'])
    assert not z['counts'].get('free_pairs') and not z['counts'].get('named_exterior')
    blocks,budgets,envs=aux
    assert len(blocks)==3 and not any(envs[1:])
    p,d,Z,_=blocks[0];U=budgets[0]
    assert (p,d)==(T,13) and Z%d and all(Z%s for s in (2,*O.primes(3000)))
    assert z['carrier'][0]['pairs']==z['carrier'][0]['single']
    stats=Counter();residual=[]
    for (i,u),q0 in sorted(envs[0].items()):
        A,B=T**i,S**u;H=A*B;qW=U//q0;lim=qW//Z
        assert 2*q0*H>3*Z and lim<H
        if lim<3001:continue
        inv=pow(A,-1,B) if B>1 else 0
        for e in range(2,qW.bit_length()+1,2):
            if 3001**e>qW:break
            lo=max(3001,root(2*q0*H//3,e)+1);hi=min(lim,root(qW,e))
            if lo>hi:continue
            w=lo;cmax=0
            while w<=Z:w*=lo;cmax+=1
            if e>cmax:hi=min(hi,root(lim,e-cmax))
            if lo>hi:continue
            assert hi<H
            xs,ys=lifts(T,i,e),lifts(S,u,e)
            stats['height_shapes']+=1;stats['crt']+=len(xs)*len(ys)
            for x,y in product(xs,ys):
                r=x+A*((y-x)*inv%B) if B>1 else x
                if lo<=r<=hi and r%2 and r%d==1:
                    stats['interval_hits']+=1
                    if Z%r==0:residual.append((i,u,e,r))
    z.update(residue_stats=dict(stats),residual=residual,closed=not residual)
    return z


if __name__=='__main__':
    for n in map(int,(a for a in sys.argv[1:] if a!='--check')):
        z,aux=evaluate(n)
        if n==16:z=close16(z,aux)
        print(json.dumps(z),flush=True)
        if '--check' in sys.argv:assert z['closed']
