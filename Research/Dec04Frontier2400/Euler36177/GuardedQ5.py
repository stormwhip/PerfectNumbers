"""Independent exact row-tariff guard for (h, alpha, q)=(102,177,5)."""
import json
from math import gcd, prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import HERE, seed, load_registry
from Verify import _arithmetic, _seed, _vp
from Census import P, BAN
from FermatJoint import divisors, root_levels, SMALL

R=(231669654363683130095909,12094715786677995586454978647)
ORDERS=(9490,66430)


def check():
    B,state=_seed(seed(102,177,5)); x=_arithmetic(state); fx=dict(state.exact)
    primes=load_registry(HERE/'Q5Registry.json')
    assert B==10**2400 and state.euler and tuple(BAN)==(7,11,13,19,31)
    assert fx=={3:6,1093:2,P:102,5:177} and state.ban==frozenset(BAN)
    targets=(177,101)
    assert tuple(fx[q]-_vp(x.sigma,q)[0] for q in (5,P))==targets
    assert primes(P) and primes(5) and all(primes(r) for r in R)
    assert len(set(R))==2 and not (set(R)&(state.ban|fx.keys()))
    for r,o in zip(R,ORDERS,strict=True):
        assert x.d%r==0 and r%5 in (2,3,4)
        assert o%2==0 and pow(r,o,P)==1 and pow(r,o//2,P)!=1
        assert all(pow(r,o//p,P)!=1 for p in divisors(o) if primes(p))
        # All prime divisors of o were checked, so the actual order equals o.

    # All remaining rows r^e have even e. For target 5, k>0 needs
    # r≡1 mod 5, e+1 divisible by 5^k, hence e>=4k. The only odd
    # bases <41 congruent to 1 are 1 and the banned primes 11,31.
    assert [r for r in range(1,41,2) if r%5==1]==[1,11,21,31]
    assert 21==3*7 and {11,31}<=state.ban and 41**4>5**6
    # The P target cannot have any length contribution since every e+1<P.
    budget=B//x.x; emax=budget.bit_length()-1
    assert 3 in fx and emax+1<P and x.x*x.d<=B
    excluded=state.ban|fx.keys()|set(R)
    examined=0; root_classes=0
    for o in divisors(P-1):
        if o<3 or o%2 or o-1>emax or 5**(o-1)>budget: continue
        maxprice=P**(6*targets[1])
        if o>=7 and 5**(o-1)>=maxprice: continue
        depth=min(targets[1],5+2*budget.bit_length()//((P.bit_length()-1)*(o-1)))
        levels=root_levels(P,o,depth)
        while depth<targets[1] and min(max(5,r) for r in levels[-1][-1])**(o-1)<=budget:
            depth=min(targets[1],depth+2)
            levels=root_levels(P,o,depth)
        for u,m,roots in levels:
            # If no residue fits the budget at this depth, no translate or
            # higher Hensel lift can fit: nonnegative representatives only grow.
            if min(max(5,r) for r in roots)**(o-1)>budget: break
            root_classes+=len(roots)
            for e in range(o-1,emax+1,2*o):
                kmax=_vp(e+1,5)[0]
                envelope=min(m*m*5**(4*kmax),m**6) if e>=6 else m*m*5**(4*kmax)
                # For e>=6 a tariff deficit implies r^e<m^6: the
                # alternative r^e<5^(6k) is impossible.
                limit=min(envelope,budget+1)
                if 5**e>=limit:
                    if e>=6 and 5**e>=min(m**6,budget+1): break
                    continue
                for residue in roots:
                    r=residue+m*max(0,(5-residue+m-1)//m)
                    if not r%2:r+=m
                    while (r.bit_length()-1)*e<limit.bit_length() and r**e<limit:
                        examined+=1
                        assert examined<=2_000_000
                        mass=r**e
                        if r not in excluded and all(r==p or r%p for p in SMALL):
                            sig=(mass*r-1)//(r-1)
                            k=_vp(sig,5)[0]
                            if mass<m*m*5**(4*k):
                                forced=x.x*x.d*(mass//gcd(x.d,mass))
                                assert forced>B or gcd(sig,prod(BAN))>1
                        r+=2*m
    margin=x.x*5**(4*targets[0])*P**(2*targets[1])*prod(r*r for r in R)
    assert 10**2432<=margin<10**2433 and margin>B
    return {'cell':[102,177,5],'method':'independent exact no-discount tariff with two forced nonsuppliers',
            'forced_primes':list(R),'orders_mod_398581':list(ORDERS),
            'half_order_residues':[pow(r,o//2,P) for r,o in zip(R,ORDERS,strict=True)],
            'crt_root_classes':root_classes,'representatives_tested':examined,
            'lower_bound_floor_log10':2432,'closed':True}


if __name__=='__main__':
    assert __debug__
    print(json.dumps(check(),separators=(',',':')))
