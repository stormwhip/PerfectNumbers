"""Density of rigorously excluded E3 source-order cylinders; no prime-density assumption."""
from math import prod,isqrt,gcd
from fractions import Fraction
if not __debug__:raise RuntimeError('Run without -O')

def counts(cut):
    qs=[i for i in range(5,cut,2) if all(i%v for v in range(2,isqrt(i)+1))]
    bans={7,11,13,19,31}
    P=prod(qs)
    local=[]
    for l in qs:
        bad={pow(2,-1,l)}|({0} if l in bans else set())
        allow=set(range(l))-bad
        excluded=allow-{1}
        local.append((len(excluded),len(allow)))
    m=3**680
    assert gcd(m,P)==1
    numer=prod(x for x,y in local); denom=prod(y for x,y in local)
    assert 0<numer<denom<P and all(1 not in ({pow(2,-1,p)}|({0} if p in bans else set())) for p in qs)
    density=Fraction(numer,denom)
    if cut in (151,201):
        m,s=8335,800; y=m*3**s; q=2*y-1
        assert gcd(m,3*prod(bans))==gcd(q,P)==gcd(y-1,P)==1
        assert pow(2,q-1,q)==1 and gcd(q,(3**857-1)//2)==1
    print('cut',cut,'prime_count',len(qs),'modulus',P,'excluded/locally-admissible',density, 'per-million floor',10**6*density.numerator//density.denominator)
    return P,numer,denom

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--cut',type=int,default=201);args=ap.parse_args();counts(args.cut)
