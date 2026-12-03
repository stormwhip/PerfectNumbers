"""Cold small-owner mass lower bound for a large linear Euler row.

Input is the established fixed (31,268),3229^102 prefix and canonical bans.
No hidden factor bank: all selected cheap-source divisibilities are rechecked.
"""
import argparse
import json
from bisect import bisect_left
from fractions import Fraction
from functools import lru_cache
from itertools import chain,islice
from math import isqrt
from pathlib import Path
import sys
from time import perf_counter

H=Path(__file__).resolve().parent
R=H.parents[1]
sys.path.insert(0,str(R/'Dec02Frontier2400'))
from VerifyOrigin61 import X,D,B,P,S,Y,prime

T=10**8
MIN_EULER=10**580
BAN=(7,11,19)
FIX=(P,S)
CAPS={P:268,S:101}
FIXED_I=Fraction(D*S,X)
ROUGH=10**11+1
MAX_BLOCK_SUPPORT=0
while ROUGH**(MAX_BLOCK_SUPPORT+1)<=D:MAX_BLOCK_SUPPORT+=1


def need(ok,msg):
    if not ok:raise ValueError(msg)


def sig(r,a):return (r**(a+1)-1)//(r-1)


@lru_cache(None)
def sieve(top):
    b=bytearray(b'\1')*(top+1)
    b[:2]=bytes(2)
    for p in range(2,isqrt(top)+1):
        if b[p]:b[p*p::p]=bytes((top-p*p)//p+1)
    return tuple(p for p in range(3,top+1,2) if b[p])


def small_divisors(z,trial,owner_cap=T):
    """Return known complete valuations, without asserting full factorization."""
    out={}
    for r in trial:
        if r*r>z:
            if 2<z<=owner_cap:out[z]=out.get(z,0)+1
            return out
        if (z%r)==0:
            a=0
            while z%r==0:z//=r;a+=1
            out[r]=a
        if z==1:return out
    if 2<z<=owner_cap and prime(z):out[z]=out.get(z,0)+1
    return out


@lru_cache(100000)
def factors(r,a,trial_limit,owner_cap=T):
    z=sig(r,a)
    return small_divisors(z,sieve(trial_limit),owner_cap)


def top_count(cap,r):
    """Max number of eventual small ordinary owners r or larger."""
    k=0;s=r*r
    while s<=cap:k+=1;s*=r*r
    return k


def tail_factor(k,euler=MIN_EULER,owner_cap=T):
    # For actual large ordinary factors (and one Euler), at most k
    # distinct ordinary bases >T => ∏(1−1/r)≥1−k/T.
    return Fraction(owner_cap,owner_cap-k)*Fraction(euler,euler-1)


def largest_tail(n,owner_cap=T):
    k=0
    while (owner_cap+1)**(2*(k+1))<=n:k+=1
    return k


def merge(need0,known,items):
    NN=need0.copy()
    for t,a in items.items():
        if t in BAN:
            return None
        NN[t]=NN.get(t,0)+a
        if t in CAPS and NN[t]>CAPS[t] or t in known and NN[t]>known[t]:
            return None
    return NN


def distinct_tail_short(r, remain, target, primes, free, unavailable):
    """Upper-envelope tail from the cheapest distinct admissible bases.

    Beyond the sieve use all odd integers, not just primes; that relaxation
    makes the monotone envelope safe even at the free-prime sentinel.
    """
    bound=Fraction(1)
    if bound>=target:return False
    for p in chain(islice(primes,bisect_left(primes,r),None),range(max(free+1,r)|1,isqrt(remain)+1,2)):
        if p in unavailable:continue
        if p*p>remain:break
        remain//=p*p
        bound*=Fraction(p,p-1)
        if bound>=target:return False
    return True


def verify(K,free=300000,trial=150000,extras=None,eu_min=MIN_EULER,owner_cap=T,block_roughness=ROUGH,satellites=(),distinct_free=False):
    """Prove mass >K for ordinary powers at r<=owner_cap or a certified satellite."""
    # D itself is larger than q, but each distinct compulsory block is below it.
    A=sig(P,268)//S; C=sig(S,102)
    need(A*C==D and eu_min>max(A,C,owner_cap) and eu_min**5>B,'large linear Euler scope')
    need(ROUGH<=block_roughness and T<=owner_cap<block_roughness and 100000<=free<owner_cap and 10000<=trial<=owner_cap,'prime scan parameters')
    satellites=frozenset(satellites)
    satellite_prime=prime
    if any(type(p) is int and p>=2**64 for p in satellites):
        from SatellitePrimes import certified
        satellite_prime=certified
    need(all(type(p) is int and owner_cap<p<eu_min and satellite_prime(p) and A%p and C%p for p in satellites),
         'satellite not prime, ordinary, and block-disjoint')
    primes=sieve(free)
    nodes=0; prune={}; max_free=0; max_used=0
    extra=extras or {}
    def stop(tag):prune[tag]=prune.get(tag,0)+1
    initial_tail=tail_factor(largest_tail(B//(eu_min*X),owner_cap),eu_min,owner_cap)
    block_support=0
    while block_roughness**(block_support+1)<=D:block_support+=1
    block_factor=Fraction(block_roughness,block_roughness-block_support)

    def dfs(known,demand,mass,I,lower):
        nonlocal nodes,max_free,max_used
        nodes+=1; max_used=max(max_used,len(known)); need(mass<=K,'search invariant')
        if I>=2:
            stop('abundance-over');return
        if any(demand[t]>a for t,a in known.items() if t in demand):
            stop('known-output');return
        pending={t:a for t,a in demand.items() if t not in known and t not in FIX}
        if any(t<lower for t in pending):
            stop('excluded-small');return
        remain=K//mass
        # X, D, Euler q and the selected small ordinary powers are
        # disjoint in support by the rough-block premise. Every other
        # large ordinary base then spends at least (owner_cap+1)^2.
        # Unforced satellites remain in this large tail; only selected ones
        # contribute to mass and are removed from the remaining tail budget.
        exterior_budget=B//(X*D*eu_min*mass)
        if not exterior_budget:
            stop('fixed-size');return
        large_tail=min(initial_tail,block_factor*tail_factor(largest_tail(exterior_budget,owner_cap),eu_min,owner_cap))
        minimum=1
        for t,a in pending.items():
            minimum*=t**(a+a%2)
            if minimum>remain:
                stop('forced-mass');return
        if pending:
            r=max(pending,key=lambda t:t**(pending[t]+pending[t]%2)); forced=True
            options=(r,)
        else:
            # When under the small-owner mass threshold and no additional
            # small owners are forced, check whether all remaining large
            # owners could bridge the gap. The bound ignores overlap with D
            # and gives already paid sizes no extra credit.
            if I*large_tail>=2:
                raise ArithmeticError(('open-tail',known,lower,nodes))
            forced=False
            options=chain(islice(primes,bisect_left(primes,lower),None),(free+1,))
            if distinct_free:
                unavailable=set(BAN)|set(FIX)|known.keys()
                target=2/(I*large_tail)
        for r in options:
            if not forced:
                if r in BAN or r in FIX or r in known:continue
                k=top_count(remain,r)
                if I*large_tail*Fraction(r,r-1)**k<2:
                    stop('free-tail');break
                if distinct_free and distinct_tail_short(r,remain,target,primes,free,unavailable):
                    stop('distinct-free-tail');break
                if r==free+1:raise ArithmeticError(('free-scan',known,lower,nodes))
                max_free=max(max_free,r)
            a=pending.get(r,1);a+=a%2
            power=r**a
            while power<=remain:
                z=(r*power-1)//(r-1)
                out=dict(factors(r,a,trial,owner_cap))
                for s in extra.get((r,a),()):
                    need(type(s)==int and (3<=s<=owner_cap or s in satellites) and satellite_prime(s) and z%s==0,'bad suggested prime')
                    zz=z;e=0
                    while zz%s==0:zz//=s;e+=1
                    out[s]=e
                nn=merge(demand,known,out)
                if nn is not None and nn.get(r,0)<=a:
                    dfs({**known,r:a},nn,mass*power,I*Fraction(z,power),lower if forced else r+1)
                else:stop('new-output-conflict')
                a+=2;power*=r*r
    dfs({}, {},1,FIXED_I,3)
    return {'bound':str(K),'nodes':nodes,'max_free':max_free,'max_owners':max_used,'prune':prune}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('exponent',type=int,nargs='?',default=60)
    p.add_argument('--factor',type=int,default=1)
    p.add_argument('--free',type=int,default=300000)
    p.add_argument('--trial',type=int,default=150000)
    p.add_argument('--extras',type=Path)
    a=p.parse_args(); t=perf_counter()
    extra={} if a.extras is None else {(r,h):ps for r,h,ps in json.loads(a.extras.read_bytes())}
    print('PASS',verify(a.factor*10**a.exponent,a.free,a.trial,extra),'time',perf_counter()-t)
