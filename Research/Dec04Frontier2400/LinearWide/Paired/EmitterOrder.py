"""Rigorously test supports for an exterior Euler's unique nonfixed ordinary supplier."""
from math import gcd,prod,isqrt
from functools import cache
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from NetGrid import X,B,D,P,S,T,A,C,Y
from NetBudget import sig,valuation,H,Z
sys.path.insert(0,str(HERE.parents[1]/'HighBlocks'))
from ExactRoot import root

@cache
def divisors(d):return tuple(p for p in range(2,d+1)if d%p==0 and all(p%v for v in range(2,isqrt(p)+1)))
@cache
def primitive(q,d):
    # Assume q prime (otherwise it is already irrelevant). The exhibited
    # element of exact order d generates the unique d-subgroup of F_q^*.
    for a in range(2,100):
        g=pow(a,(q-1)//d,q)
        if pow(g,d,q)==1 and all(pow(g,d//t,q)!=1 for t in divisors(d)):break
    else:return None
    return tuple(pow(g,j,q) for j in range(1,d) if gcd(j,d)==1)

@cache
def capsmall():
    out=[]
    for p,orders in ((P,(3,5,15)),(S,(3,269,807))):
        m=0
        for o in orders:
            for e in range(1,30):
                if p**e>T and min(H.roots0(p,o,e))>T:break
            else:raise ValueError('Hensel depth cap')
            m=max(m,e-1)
        out.append(p**m)
    assert 3**5099>B
    return prod(out)*5099  # joint index correction divides h+1, not its square

@cache
def ratio(M,q,K,extra):
    from fractions import Fraction
    z=Fraction(B**40*2**594,extra*X**40*D**5*(Y//M)**78*10**(40*K)*q**40)
    return z.numerator,z.denominator

def scan(q,M,Ksmall=None,Klarge=85,Kinternal=140,no_internal_square=False,no_large_square=False,nielsen=False,seven=False):
    assert q>10**58 and q%4==1 and (q+1)%(2*M)==0
    # Safe generic lower bounds. Internal whole unit: X*q*r^h|N;
    # external whole unit: X*D*q*r^h|N. Small branch can separately use
    # a previous supplier-removed net (own targets are debited exactly once).
    from FixedEuler import reserve
    extra=reserve(seven)
    raw=B//(X*D*q); small=raw
    if Ksmall is not None:
        den=extra*X**40*D**5*(Y//M)**78*10**(40*Ksmall)*q**40
        small=min(small,root(B**40*2**594*capsmall()**78//den,40))
    branches={'small':(3,small),'large':(T+1,raw),'internal':(5*10**12,B//(X*q))};possible=set()
    for name,(floor,room) in branches.items():
        h=0;w=1
        while w*floor**2<=room:h+=2;w*=floor**2
        for d in range(3,h+2,2):
            if (q-1)%d:continue
            # If a supplier emits q with order d, then d | h+1. At the
            # prime targets every nontrivial contributing order is odd and
            # divides h+1 as well. Generic LTE and Nielsen give a crude safe
            # ceiling on g when h+1 has neither of the needed factors 3,5,269.
            # Only use 1 when every possible h+1 has gcd(h+1,3*5*269*P*S)=1.
            lengths=range(d,h+2,2*d);K=Kinternal if name=='internal' else Klarge if name=='large' else Ksmall
            degree=(32 if seven in ('five','C5A7') else 34 if seven else 35) if name=='internal' else 40 # use the weakest applicable block rebate
            if K is not None:
                from fractions import Fraction
                num,den=ratio(M,q,K,extra)
            else:num,den=1,1
            zero=root(num//den,degree) if K is not None else room
            # For each multiple n of the exact order, if the order at either
            # target can be nontrivial, use the full generic room; otherwise
            # the entire joint flow divides the index n, by exact LTE.
            tops=0
            for n in lengths:
                if n==3 and (name=='internal' and no_internal_square or name=='large' and no_large_square):continue
                if tops>=q and name=='large':break
                if tops>=floor and tops**(n-1)>=room:break
                if gcd(n,3*5*269)==1 and K is not None:
                    g=P**valuation(n,P)*S**valuation(n,S)
                    local=min(room,zero if g==1 else root(num*g**78//den,degree))
                else:local=room
                upper=root(local,n-1)
                if K is not None and nielsen:
                    # Nielsen 3.3 separately bounds each nontrivial primitive
                    # depth t^u by t²*r. The joint index correction divides n.
                    # Multiplying bounds on *output* gives r^e, not independent
                    # lower charges for the same input. r<10^1000 follows from
                    # r^h sigma(r^h)|N and h>=2. Neither target is exceptional.
                    pactive=gcd(n,15)>1;sactive=gcd(n,3*269)>1
                    e=int(pactive)+int(sactive);coef=(P**2 if pactive else 1)*(S**2 if sactive else 1)*P**valuation(n,P)*S**valuation(n,S)
                    exponent=degree*(n-1)-78*e
                    if exponent>0:upper=min(upper,root(num*coef**78//den,exponent))
                tops=max(tops,upper)
            tops=min(tops,T if name=='small' else max(A,C) if name=='internal' else room)
            if tops<floor:continue
            if tops>=q and name=='large':possible.add(name);break # nontrivial lifts remain
            rs=primitive(q,d)
            if rs is None:possible.add(name);break
            if name=='internal':
                ok=False
                for Z,ell in ((A,269),(C,103)):
                    if Z%q==0:raise ValueError('not an exterior Euler')
                    period=2*ell*q; inv=pow(2*ell,-1,q)
                    for u in rs:
                        v=1+2*ell*((u-1)*inv%q)
                        lo=max(0,-((v-floor)//period));hi=(min(tops,Z)-v)//period
                        if hi-lo+1>1500:ok=True;break
                        if any(Z%(v+period*k)==0 for k in range(lo,hi+1)):ok=True;break
                    if ok:break
                if ok:possible.add(name);break
            elif any(floor<=r<=tops and r%2 for r in rs):possible.add(name);break
    return possible
