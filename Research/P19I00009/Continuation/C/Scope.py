"""Bind f18 to the historical exact second front; authenticate named sigma owners."""
from functools import cache
from math import gcd, prod
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
P19 = HERE.parents[1]
RESEARCH = P19.parent
sys.path[:0] = [str(P19/'D'), str(P19), str(RESEARCH/'ProofTreeV22')]
from Survey import O, R, state
from Linear import ratio_data, losses, strip
from BigPrime import PrimeRegistry, prime64

B = 10**2400
T = 243270318891483838103593381595151809701
S = 42409
EXPECTED = (1,2,4,6,8,10,12,14,16,18,20,22,24,26,28)
STOCK = O.owner_registry()
SIG = R.C.sigma
VP = R.C.valuation
P8 = 52411333908778589270872261
P8_NM1 = (23149823,229049771243)
P26 = 8510209621384767948116416045130545083538986229
F26 = 2198434609497007190601109


@cache
def p8_prime():
    # Pocklington: a fully authenticated part of P8-1 exceeds sqrt(P8).
    k = prod(P8_NM1)
    assert (P8-1)%k == 0 and k*k>P8 and len(set(P8_NM1))==len(P8_NM1)
    assert all(prime64(q) and pow(2,P8-1,P8)==1 and gcd(pow(2,(P8-1)//q,P8)-1,P8)==1 for q in P8_NM1)
    return True


@cache
def packages():
    from H14F18 import CHAIN, P
    from C.H20Owners import CHAINS as E20
    def ec(path):
        z=json.loads(path.read_bytes())
        return z['ecpp'] if 'ecpp' in z else z
    return tuple(PrimeRegistry(q) for q in ({str(P):CHAIN}, E20,
                  *(ec(P19/f'H{h}F18Registry.json') for h in (16,18)),
                  *(ec(P19/'C'/f'H{h}OwnerRegistry.json') for h in (24,)),
                  ec(P19/'C'/'H28Registry.json'),ec(P19/'H32OwnerRegistry.json'),
                  ec(HERE/'H26Primes.json'),ec(HERE/'H24Daughter.json'),ec(HERE/'H22Daughter.json'),
                  ec(HERE/'H18Daughter.json')))


@cache
def prime(q):
    if q==P8:return p8_prime()
    return STOCK(q) or any(reg(q) for reg in packages())


def scope(h):
    assert __debug__ and h in EXPECTED and R.B==B and R.T==T and R.SECOND[18]==S
    assert SIG(19,30)==T and SIG(T,18)%S==0 and all(prime(p) for p in (19,T,S))
    coverage=json.loads((P19/'Coverage.json').read_bytes())
    assert coverage['base']=='52f4c867ea2f031a85ccdab2b93a0feec6c8c0b0' and coverage['key']==[19,30]
    # Compare the exact frozen checkpoint, not a reconstructed list of candidate numbers.
    assert tuple(coverage['seconds_remaining']['18'])==EXPECTED
    return {19:30,T:18,S:h}


@cache
def factors(h):
    from H14F18 import run as h14
    from C.H20Owners import authenticate as h20
    from C.H24Factors import authenticate as h24
    from C.H28Price import F as h28
    f2=(3,13,223,206803)
    table={2:f2,4:(11,491,3571,12611,13299301),6:(43,2890091,34695907,1349274194381),
           8:(*f2,3,37,P8),10:(89,1511786519,139865333555215418414870895127016861),
           22:(529193412122147,3486723252108824265000136441,345187481138292622844800886903949717095755146452651593639933),
           26:(*f2,3,37,P8,3,4969,705993193,F26,P26),28:h28}
    if h in (12,14,16,18):f=tuple(h14(True,h)['secondary_factors'])
    elif h==20:
        from D.F18H20Factors import PARTS
        f=tuple(r for ps in PARTS.values() for r in ps)+(35989637117689062617083,2233708923792387433596542527687)
        assert f==h20()[0]
    elif h==24:f=h24()[0]
    else:f=table[h]
    assert all(prime(q) for q in f)
    assert prod(f)==SIG(S,h)
    return tuple(sorted(set(f)-scope(h).keys()))


def init():
    O.owner_registry=lambda:prime
