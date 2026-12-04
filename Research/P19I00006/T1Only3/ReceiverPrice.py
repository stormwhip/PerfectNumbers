"""Exact compulsory-receiver prices for the t=1 key (all support branches)."""
from functools import cache
import json
from math import gcd, prod
from pathlib import Path
import sys

H=Path(__file__).resolve().parent
R=H.parents[1]
sys.path.insert(0,str(R/'ProofTreeV22'))
from BigPrime import prime64,load_registry

B=10**2400
Q=109912203092239643840221
FACTORS={3262949:{2:2,13:1,131:1,479:1},16842464147039939:{2:1,11:2,268547:1,259161187:1}}


def vp(n,q,cap):
    a=0
    while a<cap and n%q==0:
        n//=q
        a+=1
    return a


def rejected(r):
    if r<2**64:
        return not prime64(r)
    return any(r%p==0 or pow(p,r-1,r)!=1 for p in (2,3,5,7,11,13,17,19,23,29,31,37))


@cache
def g(target):
    primes=FACTORS[target]
    assert prime64(target) and all(prime64(p) for p in primes)
    assert prod(p**e for p,e in primes.items())==target-1
    return next(a for a in range(2,101) if all(pow(a,(target-1)//p,target)!=1 for p in primes))


def price(target, cap, weight):
    # Each exponent e within the budget satisfies e+1 <= 5031 < target.
    index=5031
    assert 3**index>B and index<target
    relevant=[o for o in range(3,index+1,2) if (target-1)%o==0]
    assert relevant and all(o-1>=weight for o in relevant)
    generator=g(target)
    powers=[target**j for j in range(cap+1)]
    rebate={}
    for o in relevant:
        E=o-1
        # If a candidate fails b^E >= target^(weight*v), then b <
        # target^v, because E>=weight. At depth min(v,H) it equals the
        # least residue of its class; the cap and H make this exhaustive.
        height=(weight*cap+E-1)//E
        omega=pow(generator,(target-1)//o,target)
        roots=[pow(omega,j,target) for j in range(1,o) if gcd(j,o)==1]
        for k in range(1,height+1):
            for b in roots:
                if b<3 or b%2==0 or b in (19,Q,target):continue
                v=vp(pow(b,o,powers[cap])-1,target,cap)
                num=powers[v]**weight
                den=b**E
                if den>=num or rejected(b):continue
                old_num,old_den=rebate.get(b,(1,1))
                if num*old_den>den*old_num:rebate[b]=num,den
            if k<height:
                m=powers[k]
                N=m*target
                roots=[b + m*(-((pow(b,o,N)-1)//m)*pow(o*pow(b,o-1,target),-1,target)%target) for b in roots]
    return prod(n for n,d in rebate.values()),prod(d for n,d in rebate.values()),len(rebate)


def verified_caps():
    assert __debug__
    assert ((19**19-1)//18)==Q and load_registry(R/'Dec04Frontier2400/LowKeys/Registry.json')(Q)
    a,b=FACTORS
    X0=19**18*Q
    assert 2*a*b==Q+1 and all(prime64(p) for p in (a,b,19))
    caps={}
    for p,r,weight in [(a,b,12),(b,a,10)]:
        live=[]
        e=2
        while X0*r*p**e<=B:
            L=X0*r*p**e
            if L<=B:
                live.append(e)
            e+=2
        # A row supplying p might itself be r. Don't multiply r's compulsory
        # square with the price unless it has no allowed order returning p.
        no_r=all(pow(r,o,p)!=1 for o in range(3,5032,2) if (p-1)%o==0)
        base=X0*r*r if no_r else X0
        # One finite highest-valuation kernel; separate earlier strict ends
        # are derived using appropriately capped prices, not assumed monotone.
        first=None
        for v in range(2,live[-1]+1,2):
            if base*p**(v+weight*(v-1))<=B:continue
            U,V,k=price(p,v-1,weight)
            if base*p**(v+weight*(v-1))*V>B*U:
                first=(v,k)
                break
        assert first is not None
        caps[p]=first[0]-2
        # For all later actual receiver exponents, the same capped price
        # applies to at least first[0]-1 input units, since sums of capped
        # nonnegative contributions are at least the cap of their sum.
        print(json.dumps(dict(t=1,receiver=p, other_receiver=r, weight=weight,
                              proven_strict_exponents_start=first[0],exceptions=first[1],
                              other_receiver_no_supply=no_r,raw_tail=e)),flush=True)
    return caps


if __name__=='__main__':
    verified_caps()
