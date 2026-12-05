"""Bounded w4/w4 T/19 two-receiver market without a small-prime cutoff."""
from fractions import Fraction
from functools import cache
from itertools import product
from math import gcd, isqrt, lcm, prod
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'Lead')]
import H1JointPrice as P
from H1Five import sig_mod
from H1ZeroBudget import live_scope
from H1Positive66 import small_data

T=P.T; S=P.S; B=P.B; Q=19
TARGETS=(2,4,6,10,12)
EXPECTED=((2,2123,35,2),(4,2122,39,3),(6,2137,35,2),(10,2151,35,2),(12,2158,35,2))


@cache
def roots19(d,k):
    r=P.lift(Q,d,k); m=Q**k
    assert len(set(r))==len(r)==sum(gcd(x,d)==1 for x in range(1,d+1))
    assert all(0<x<m and pow(x,d,m)==1 and all(pow(x,d//p,Q)!=1 for p in P.factors(d)) for x in r)
    return r


@cache
def max_power(cap,p):
    w=1; r=0
    while w*p<=cap:w*=p;r+=1
    return r


@cache
def exceptions(cap,J,H,work=450000):
    """All possible negative-price bases, or None on the explicit work limit."""
    found=set(); done=0
    hmax=max_power(cap,3)
    assert hmax+1<T
    # For p≡1 (mod 19), h≥19^b−1≥2b. In other ramified
    # cases r>0, h≥3·19^r−1≥2(r+1), and b≤(r+1)(b−r).
    # The modulus M·19^(b−r) therefore still spans the full
    # negative-price interval even though it loses r factors of 19.
    # T unramified; order 1 is impossible whenever j>0.
    orders=[d for d in range(3,hmax+2,2) if (T-1)%d==0]
    previous={}
    for j in range(J+1):
        M=T**j
        if j==0:
            Tparts=[(1,(0,))]
        else:
            Tparts=[]
            for d in orders:
                if j>1 and d not in previous:continue
                r=P.roots(d,j)
                if min(r)**(d-1)<=cap:Tparts.append((d,r))
            previous=dict(Tparts)
        for b in range(H+1):
            if j==b==0:continue
            Qparts=[]
            if b==0:Qparts.append((1,1,(0,)))
            else:
                # Base 1 mod 19: the return is the index valuation b.
                if Q**b<=hmax+1:Qparts.append((Q**b,Q,(1,)))
                # Ordinary order 3/9; add the index's v19 from LTE.
                for d in (3,9):
                    power=1
                    for r in range(b):
                        if d*power>hmax+1:break
                        N=Q**(b-r)
                        Qparts.append((d*power,N,roots19(d,b-r)))
                        power*=Q
            m4=(M*Q**b)**4
            for (d,xs),(k,N,ys) in product(Tparts,Qparts):
                h=lcm(d,k)-1
                if h<2 or h>hmax:continue
                period=M*N
                assert h>=2 and (b==0 or h*(0 if N==1 else max_power(N,Q))>=2*b)
                inv=pow(M,-1,N) if N!=1 else 0
                for x in xs:
                    if x and (x.bit_length()-1)*(2*h)>=m4.bit_length():continue
                    for y in ys:
                        done+=1
                        if done>work:return None,done
                        p=x+M*((y-x)*inv%N)
                        assert 0<=p<period
                        if p in found or not P.possible(p,()):continue
                        if (p.bit_length()-1)*h>=cap.bit_length():continue
                        if (p.bit_length()-1)*(2*h)>=m4.bit_length():continue
                        w=p**h
                        if w<=cap and w*w<m4 and pow(2,p-1,p)==1:found.add(p)
    return found,done


def optimal(cols,J,H):
    grid={(0,0):1}
    for col,optional in cols:
        new=grid.copy() if optional else {}
        for (j,b),x in grid.items():
            for (a,c),y in col.items():
                key=(j+a,b+c)
                if key[0]>J or key[1]>H:continue
                v=x*y
                if key not in new or v<new[key]:new[key]=v
        grid=new
    return grid


def run(es=TARGETS, work=450000):
    assert __debug__
    scope=live_scope()
    assert es and set(es)<=set(TARGETS)<=scope.keys() and len(es)==len(set(es))
    ps,tree=small_data()
    bans=(3,)
    results=[]
    for e in es:
        fixed={**P.F,5:e}
        P._proof_inputs(fixed,bans,2,4)
        X,Y,D=P.state(fixed)
        assert D%3 and Y%3
        gaps={p:u-P.val(Y,p) for p,u in fixed.items()}
        J,H=gaps[T],gaps[Q]
        assert min(gaps.values())>=0
        known=tuple(P.divisors(D,tree))+{10:(12207031,),12:(305175781,)}.get(e,())
        reg=P.O.owner_registry()
        assert len(known)==len(set(known)) and all(reg(p) and p not in fixed and D%p==0 for p in known)
        par={p:(lambda a:a+a%2)(P.val(D,p)) for p in known}
        A={**fixed,**par}
        z=prod(P.R.C.sigma(p,h) for p,h in A.items()); x=prod(p**h for p,h in A.items());
        if z>2*x:
            results.append(dict(v5=e,closed=True,reason='mandatory_abundance'))
            continue
        rough=P.strip(D,known)
        blocks=P.components([P.strip(v,(2,*fixed,*known)) for p,h in fixed.items() for v in P.cyclo(p,h+1)])
        assert gcd(rough,tree[0])==1 and prod(blocks)==rough
        debt=sum(isqrt(r)**2!=r for r in blocks)
        U=B//(x*rough*(P.CAP+1)**debt)
        if U==0:
            results.append(dict(v5=e,closed=True,reason='mandatory_mass'))
            continue
        cap=B//X
        outer=P.outer_capacity()
        assert cap<=outer
        pool,workdone=exceptions(outer,J,H,work)
        if pool is None:
            results.append(dict(v5=e,closed=False,reason='bounded_work',workdone=workdone))
            continue
        # Receiver capacities other than the two dual-priced axes are only
        # checked per row. This weakens the previous named DP, safely.
        moduli=tuple((q,q**(a+1)) for q,a in gaps.items())
        tpow=[T**(4*j) for j in range(J+1)]
        qpow=[Q**(4*b) for b in range(H+1)]
        den=lambda j,b:tpow[j]*qpow[b]
        cols=[]
        for p in sorted(set(par)|(pool-fixed.keys()-set(bans))):
            h=par.get(p,2); w=p**h; col={}
            lim=U*w if p in par else U if D%p else cap
            ms=tuple((q,m) for q,m in moduli)
            while w<=lim:
                if all(sig_mod(p,h,m) for _,m in ms) and sig_mod(p,h,3):
                    j=P.return_t(p,h)
                    b=P.val(sig_mod(p,h,Q**(H+1)),Q)
                    if j<=J and (p in par or w*w<den(j,b)):
                        if p in par or z*P.R.C.sigma(p,h)<=2*x*w:col.setdefault((j,b),w)
                w*=p*p; h+=2
            cols.append((col,p not in par))
        dp=optimal(cols,J,H)
        if not dp:
            results.append(dict(v5=e,closed=True,reason='empty_market',workdone=workdone))
            continue
        best=X*X*den(J,H)*min(Fraction(w*w,den(*v)) for v,w in dp.items())
        results.append(dict(v5=e,closed=best>B*B,floor=(len(str(best.numerator//best.denominator))-1)//2,
                            workdone=workdone,named=len(par),rebate_bases=len(pool),dp=len(dp)))
    return dict(scope=[18,1,0],selected=list(es),results=results)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('e',nargs='*',type=int); a.add_argument('--work',type=int,default=450000)
    a.add_argument('--check',action='store_true')
    opt=a.parse_args(); assert 1<=opt.work<=450000
    z=run(tuple(opt.e) or TARGETS,opt.work)
    if opt.check:
        assert not opt.e
        assert all(not x['closed'] and x['rebate_bases']==8 and x['workdone']==2714 for x in z['results'])
        assert tuple(tuple(x[k] for k in ('v5','floor','dp','named')) for x in z['results'])==EXPECTED
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
