"""Independent roughness verification for the three anonymous cyclotomic blocks
that the (3,12) reductions price.

Theory input (read-only): Research/Night2400/B/HardAtomRoute.md lines 3-10 and
ProofAtoms.md line 3 state that the three blocks used in the branch arguments
have no prime factor <= 2*10^7.

Claim verified here (exact integer arithmetic, no factorisation):
  for n prime and P a prime with n not dividing P and P != 1 (mod n), every prime
  divisor r of D = Phi_n(P) = (P^n-1)/(P-1) has ord_r(P) = n, hence r = 1 (mod n);
  r is odd and n is odd, so r = 1 (mod 2n).  Therefore it suffices to test
  D % r for all r = 1 (mod 2n) below the endpoint.  D itself is known not to be
  a square (Bennett-Levin), so D > 2*10^7 already; the test below excludes every
  prime factor <= 2*10^7, which is the statement used by the reductions.

Blocks:
  Phi_103(398581)   (branch v_797161=1, v_398581=102)
  Phi_109(398581)   (branch v_797161=1, v_398581=108)
  Phi_97(797161)    (branch v_797161=96)

The stronger > 10^11 roughness asserted in ProofAtoms.md ("an exhaustive local
sieve raised the certified roughness test to 10^11") is NOT replayed here; it
would need 4.6e8 wheel points.  This script verifies the > 2*10^7 endpoint.

Run:  python -I -S -B -X int_max_str_digits=0 AtomRough.py
"""
from math import isqrt

LIMIT = 2 * 10 ** 7
BLOCKS = ((398581, 103), (398581, 109), (797161, 97))


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def phi_prime_block(P, n):
    assert is_prime(P) and is_prime(n)
    assert P % n != 1, (P, n)          # n does not divide D
    assert P % n != 0
    D = (P ** n - 1) // (P - 1)
    assert isqrt(D) ** 2 != D          # block is nonsquare
    step = 2 * n
    r = 1
    tested = 0
    while r < LIMIT:
        if r > 1:
            assert D % r != 0, (P, n, r)
            tested += 1
        r += step
    return D, tested


def main():
    out = {}
    for P, n in BLOCKS:
        D, tested = phi_prime_block(P, n)
        out[f"Phi_{n}({P})"] = dict(digits=len(str(D)), wheel_points=tested,
                                    endpoint=LIMIT)
        print(f"PASS AtomRough Phi_{n}({P}): {len(str(D))} digits, "
              f"no divisor r = 1 mod {2 * n} below {LIMIT} "
              f"({tested} wheel points)")
    print("pass: D nonsquare and all prime factors > 2*10^7 for the three blocks")
    print("ATOMROUGH PASS")
    return out


if __name__ == "__main__":
    main()
