"""Exact t=18 structural exclusions and remaining satellite scopes (read-only)."""
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[2]
sys.path.insert(0, str(R/'ProofTreeV22'))
from BigPrime import certify_ecpp, load_registry, prime64

B, Q, P, S = 10**2400, 109912203092239643840221, 19, 682621057


def sigma(p, f):
    return (p**(f+1)-1)//(p-1)


def base():
    A = sigma(Q, 18)
    C = A//(P*S)
    assert prime64(P) and prime64(S)
    assert load_registry(R/'Dec04Frontier2400/LowKeys/Registry.json')(Q)
    assert Q == sigma(P, 18) and Q % P == 1
    assert A == P*S*C and gcd(C,P*S*Q)==1 and S % 4 == 1
    assert len(str(C)) == 405 and C % 8 == 5 and pow(2, C-1, C) != 1
    # For any prime d|C, d != 19 and d cannot divide Q-1 (else d|19).
    # Hence ord_d(Q)=19 and d is 1 (mod 38).
    assert all(C % r for r in range(39, 10**7+1, 38))
    return A, C


def axis(A, C):
    X0 = P**18*Q**18
    kept, parity, size = {}, [], []
    f = 1
    while X0*C*S**f <= B:
        if f % 4 == 3:
            parity.append(f)
        else:
            X = X0*S**f
            raw = Q*A*sigma(S,f)
            assert (raw & -raw) == 1+f%2
            odd = raw//(1+f%2)
            D = odd//gcd(X, odd)
            assert gcd(X,D)==1 and raw <= 2*X
            if X*D > B:
                size.append(f)
            else:
                kept[f] = (X,D,raw)
        f += 1
    assert f==177 and len(parity)==44 and len(size)==66
    assert list(kept) == [f for f in range(1,89) if f%4!=3]
    return kept


def branch_cuts(kept, C):
    # The exact sigma rows already exceed 2 with four forced ordinary bases.
    X,D,raw = kept[29]
    candidates = [3,7,11,31]
    assert all(prime64(r) and r%4==3 and D%r==0 for r in candidates)
    assert raw*prod(sigma(r,2) for r in candidates) > 2*X*prod(r*r for r in candidates)

    # The disjoint satellite block at f=88 is Phi_89(S). Both 179 and a
    # second prime congruent to 3 mod 4 are forced ordinary and need a top-up.
    X,D,_ = kept[88]
    W = sigma(S,88)
    assert D==C*W and gcd(C,W)==1 and prime64(89) and W%89==1
    assert prime64(179) and 179%4==3 and W%179==0 and W%179**2!=0
    assert (W//179)%4==3
    # Any prime dividing W must be 1 mod 178 by the same order argument;
    # W/179 has another p=3 mod 4 of odd multiplicity. Its valuation in
    # D has the same parity because gcd(C,W)=1, so N pays at least p again.
    assert B//(X*D)==634 and X*D*179**2>B
    # Independent small parity proof also checks f=84 (overlaps forest coverage).
    X,D,_ = kept[84]
    chains = json.loads((HERE/'Satellite84.json').read_bytes())
    primes = {int(p) for p in chains}
    assert len(primes)==3
    for p in primes:
        assert certify_ecpp(p,chains[str(p)]) and p%4==3 and D%p==0 and D%p**2!=0
    assert X*D*prod(primes)>B
    # A discovered 580-digit prime is verified with its local ECPP chain.
    X,D,_ = kept[66]
    [(label, witness)] = json.loads((HERE/'Satellite66.json').read_bytes()).items()
    p = int(label)
    assert len(label)==580 and certify_ecpp(p,witness)
    assert p%4==3 and D%p==0 and D%p**2!=0 and X*D*p>B
    return [29,66,84,88]


def internal_cut(C):
    # 'Internal' here means r | sigma(Q^18), not r | sigma(S^f) only.
    # The known satellite S<Q cannot return Q via r+1. For the remaining
    # Euler primes in C, put r*x=C and check its least positive CRT residue.
    assert S+1 < Q and C%Q!=0
    M = Q**9
    w = (-C)%M
    assert w>0 and (2*M-1)*w>C
    return 9


def main():
    if not __debug__:
        raise SystemExit('assertions required')
    A,C = base()
    kept = axis(A,C)
    excluded = branch_cuts(kept, C)
    print(json.dumps({'key':[19,18], 't':18, 'status':'OPEN',
                      'satellite':S, 'raw_satellite_tail':177,
                      'satellite_live_before_cuts':list(kept),
                      'satellite_excluded':excluded,
                      'satellite_remaining':sorted(set(kept)-set(excluded)),
                      'C405_prime_factors_strictly_gt':10**7,
                      'Q_internal_Euler_return_excluded_from':internal_cut(C)}))


if __name__=='__main__':
    main()
