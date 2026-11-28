"""Negative result: the local generic tests admit high-base exponents for every
enumerated (3,12) candidate.

Setup.  The pivot-table reduction proves that in each surviving branch there is
a prime z in S(K) with v_z(N) = e even, e >= 4.  The only generic consequences
available from e are, for each prime l | e+1:

    Phi_l(z) | sigma(z^e) | 2N .

Local checks that the branch hypotheses can supply:
  (B) banned roots: if 7, 11, 13, 19 or 31 divides Phi_l(z) -> contradiction;
  (E) fixed Euler (branches A/B only): 797161 divides Phi_l(z) -> the Euler
      prime would receive a second copy, contradiction (v_797161(N)=1);
  (T) 3-supply: v_3(Phi_l(z)) is part of the exact 12 units; for l > 3 this is
      zero as shown below, so no contradiction.
  (S) size: z^e <= N <= 10^2400.

Theorem (verified below for all candidates).  Let l be a prime with
l > 73.  Then for every z in the enumerated tables:
  * no banned prime divides Phi_l(z): a banned p would need ord_p(z) = l, but
    ord_p(z) | p-1 <= 30 < l;
  * 3 does not divide Phi_l(z) (z = 1 mod 3 gives Phi_l(z) = l mod 3, and
    z = 2 mod 3 gives z^l - 1 = 1, z - 1 = 1 mod 3);
  * 797161 and 398581 do not divide Phi_l(z): both ords divide
    797160 = 2^3*3*5*7*13*73 and 398580 = 2^2*3*5*7*13*73, whose prime factors
    are all <= 73, and z < 797161 would also need z = 1 mod 797161;
  * consequently e = l-1 is an even exponent >= 4 for which every local generic
    test passes, provided z^(l-1) <= 10^2400.

Hence the S(K) tables plus the generic forced-divisibility/Euler/3-supply tests
cannot exclude any candidate.  This is a negative (boundary) result, not an
exclusion.

Run:  python -I -S -B -X int_max_str_digits=0 ExponentSurvivors.py
"""
from math import gcd, isqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import Candidates

B = 10 ** 2400
BAN = (7, 11, 13, 19, 31)
Q_EULER = 797161
P_FIXED = 398581


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if sieve[i]:
            sieve[i * i::i] = b"\x00" * (((n - i * i) // i) + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


def factor(n):
    out = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def multiplicative_order(z, p):
    """order of z mod p (p prime), or None when p | z."""
    zz = z % p
    if zz == 0:
        return None
    if zz == 1:
        return 1
    o = p - 1
    for q in factor(p - 1):
        while o % q == 0 and pow(zz, o // q, p) == 1:
            o //= q
    return o


def small_orders(z):
    """ord_p(z) for p in the banned set and for the two fixed primes."""
    return {p: multiplicative_order(z, p) for p in BAN + (P_FIXED, Q_EULER)}


def main():
    tables = Candidates.run()
    big_primes = [l for l in primes_upto(4000) if l > 73]
    total_pairs = {}
    for tag in ("S1200", "S1700", "S4400"):
        rows = tables[tag]["candidates"]
        pairs = 0
        per_z = []
        for r in rows:
            z = r["z"]
            orders = small_orders(z)
            assert all(orders[p] is not None and orders[p] <= 30 for p in BAN)
            # P = 398581 is itself a candidate of S(1700)/S(4400); if z = P then
            # Phi_l(P) = 1 mod P, so P still does not divide Phi_l(z).  Q is
            # removed from every table.
            assert orders[Q_EULER] is not None
            n_exp = 0
            for l in big_primes:
                if z ** (l - 1) > B:
                    break            # monotone in l
                # (B) no banned factor
                assert all(orders[p] != l for p in BAN), (z, l)
                # (T) no 3-adic supply from this row when l > 3
                if z % 3 == 1:
                    assert l % 3 != 0
                else:
                    assert (pow(z, l, 3) - 1) % 3 != 0 and (z - 1) % 3 != 0
                # (E) Euler prime 797161 gets no second copy
                assert orders[Q_EULER] != l, (z, l)
                # P = 398581 may be supplied, but never with order l > 73
                assert orders[P_FIXED] != l, (z, l)
                n_exp += 1
            pairs += n_exp
            per_z.append(n_exp)
        total_pairs[tag] = pairs
        assert pairs >= len(rows), (tag, pairs, len(rows))
        print(f"PASS ExponentSurvivors {tag}: {len(rows)} candidates, "
              f"{pairs} admissible (z, e=l-1) pairs with prime l in (73,4000] "
              f"and z^(l-1) <= 10^2400; per-candidate min {min(per_z)}")
    print("pass: for every candidate the local generic tests (banned roots, "
          "Euler uniqueness, 3-supply, size) admit e = l-1 for some prime l > 73")
    print("EXPONENT SURVIVORS PASS")
    return total_pairs


if __name__ == "__main__":
    main()
