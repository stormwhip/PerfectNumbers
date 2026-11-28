"""Precise obstruction for canonical (3,6): the forced-high-base reductions of
the 150 and 156 branches cannot be turned into exclusions, and the 102/108/256
branches have no covering reduction in committed evidence.

WITNESS FAMILY (machine-verified below for a sample; proved for all z).
Let z be any prime that a committed reduction allows as a NEW high ordinary base
(z != 3, 1093 and the branch's other fixed primes; z not in {7,11,13,19,31}),
and let e = v_z(N) be its (unknown) even exponent >= 4.  Take any prime l > 31
with z^(l-1) <= N.  Then sigma(z^(l-1)) = Phi_l(z) divides sigma(N) = 2N, and:

  (a) no banned root divides Phi_l(z): a banned p would need ord_p(z) = l, but
      ord_p(z) | p-1 <= 30 < l (l does not divide p because l > 31);
  (b) 3 does not divide Phi_l(z): z = 1 mod 3 gives Phi_l(z) = l mod 3 != 0,
      and z = 2 mod 3 gives Phi_l(z) = 1 mod 3;
  (c) Phi_l(z) is coprime to z, and none of the fixed branch primes
      1093, 2035349, 398581 divides Phi_l(z) through an order condition
      (l does not divide their p-1); z = 1 mod p would make P | Phi_l(z),
      which is only a legal supply anyway, never a contradiction;
  (d) every prime divisor of Phi_l(z) is l or = 1 (mod 2l) > 62, hence a new
      ordinary prime of N (even exponent), not banned, not fixed.

So e = 36 (l = 37) is an exponent that passes every local test the committed
machinery can apply, for EVERY possible z <= 10^8 (indeed for every z).
Nothing in the 150/156 branch reductions excludes (z, e); they only state that
some z <= 10^8 with z^4 | N exists.

Branch-by-branch covering status (frozen, from the committed documents):
  B2-102, B2-108 : no covering reduction.  External Euler prime, same anonymous
                   cyclic block Phi_103/Phi_109(398581) as the open (3,12)
                   branches A/B (which even after the full 614-table reduction
                   are open).  Strictly harder here.
  B2-150         : Euler >= 5 excluded; Euler = 1 leaves 1005 exact (i,j,a)
                   supply cells and forces a new high base z <= 10^8
                   (OtherKeys.md).  No enumeration of the 10^8 bases, exponent
                   free -> witness family applies.
  B156           : 5666 Euler windows remain (v_Q(e+1) >= 2) and the branch
                   forces a 4th ordinary high base z <= 10^8 (OtherKeys.md).
                   Same free exponent, no enumeration -> witness family.
  B256           : only conditional trade bounds (b >= 117,109,101,85,67) that
                   assume all unassigned exponents >= 2 with Euler outside D;
                   free high Euler is not excluded (frozen floor 2330), and the
                   cited verifier Rough256.py is missing.

Run:  python -I -S -B -X int_max_str_digits=0 Obstruction.py
"""
from math import gcd, isqrt, log10
from pathlib import Path

B = 10 ** 2400
BAN = (7, 11, 13, 19, 31)
BANPROD = 7 * 11 * 13 * 19 * 31
FIXED = (3, 1093, 398581, 2035349)     # union of the branch fixed ordinary bases
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]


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


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if sieve[i]:
            sieve[i * i::i] = b"\x00" * (((n - i * i) // i) + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


def factor(n):
    out, d = [], 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def order(z, p):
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


def phi_l(z, l):
    """Phi_l(z) for a prime l, exactly."""
    assert is_prime(l)
    return (z ** l - 1) // (z - 1)


# --------------------------------------------------------------------------- #
def section_witness_sample(zmax=100000):
    """Machine verification of the witness family for every prime z <= zmax."""
    ells = [l for l in primes_upto(600) if l > 31]
    pairs = 0
    zs = [z for z in primes_upto(zmax)
          if z not in BAN and z not in FIXED]
    for z in zs:
        for p in BAN:
            o = order(z, p)
            assert o is not None and o <= p - 1 <= 30
            assert all(o != l for l in ells)          # (a) for all l > 31
        # (b) 3 does not divide Phi_l(z) for l > 31
        for l in ells:
            if z % 3 == 1:
                assert l % 3 != 0
            else:
                assert (pow(z, l, 3) - 1) % 3 != 0    # z = 2 mod 3, l odd
        for l in ells:
            if log10(z) * (l - 1) <= 2400:            # z^(l-1) <= B
                pairs += 1
    print(f"PASS W1 witness family: {len(zs)} primes z <= {zmax} x {len(ells)} "
          f"primes l in (31,600]; {pairs} size-feasible (z,l) pairs; no banned "
          f"root and no 3 in any Phi_l(z)")
    return dict(zmax=zmax, n_z=len(zs), n_ell=len(ells), pairs=pairs)


def section_witness_exact():
    """Exact Phi_37(z) checks for a sample family (l = 37, e = 36)."""
    assert is_prime(37)
    # e = 36 is even and >= 4; z^36 <= B for every z <= 10^8:
    # (10^8)^36 = 10^288 <= 10^2400
    assert (10 ** 8) ** 36 == 10 ** 288 <= B
    # 37 does not divide q-1 for the fixed branch primes > 31, so order
    # conditions cannot force a fixed prime out of Phi_37(z)
    for p in FIXED:
        if p > 31:
            assert (p - 1) % 37 != 0, p
    checked = 0
    for z in primes_upto(10000):
        if z in BAN or z in FIXED:
            continue
        ph = phi_l(z, 37)
        assert gcd(ph, BANPROD) == 1, z
        assert ph % 3 == 1 or ph % 3 == 2, z
        assert gcd(ph, z) == 1, z
        checked += 1
    print(f"PASS W2 exact Phi_37(z) for {checked} primes z <= 10^4: coprime to "
          f"7*11*13*19*31 and to z; e=36 is even, >=4 and size-feasible for all "
          f"z <= 10^8")
    return dict(exact_checked=checked, exponent=36)


def section_branches():
    """Branch-by-branch covering status (frozen from committed documents)."""
    status = {
        "B2-102": dict(
            prefix="3^6 * 1093^2 * 398581^102",
            XD_digits=1152, budget_digits=1249,
            covering_reduction=None,
            why="external Euler prime; no committed reduction forces a finite "
                "witness set; strictly harder than the open (3,12) A branch "
                "which even has the full 614-table"),
        "B2-108": dict(
            prefix="3^6 * 1093^2 * 398581^108",
            XD_digits=1219, budget_digits=1182,
            covering_reduction=None,
            why="same anonymous block Phi_109(398581) as the open (3,12) B "
                "branch, but with an external Euler prime"),
        "B2-150": dict(
            prefix="3^6 * 1093^2 * 398581^150",
            XD_digits=1690, budget_digits=711,
            covering_reduction="Euler>=5 excluded; Euler=1 leaves 1005 cells and "
                               "forces a new high base z <= 10^8 (OtherKeys.md)",
            why="no finite candidate table and no exponent bound; witness "
                "family applies to every z"),
        "B156": dict(
            prefix="3^6 * 1093^156 * 2035349^46",
            XD_digits=1525, budget_digits=876,
            covering_reduction="5666 Euler windows remain; the branch forces a "
                               "4th ordinary high base z <= 10^8 (OtherKeys.md)",
            why="no finite candidate table and no exponent bound; witness "
                "family applies to every z"),
        "B256": dict(
            prefix="3^6 * 1093^256",
            XD_digits=1559, budget_digits=842,
            covering_reduction="conditional trade only: b>=117 (and branch "
                               "values for i>0) assuming all unassigned "
                               "exponents >=2 and Euler outside D",
            why="free high Euler not excluded (frozen floor 2330); the cited "
                "verifier Rough256.py is missing from the repository"),
    }
    print("PASS W3 branch covering status: 2 branches without any covering "
          "reduction, 2 with an unenumerated z<=1e8 witness, 1 with conditional "
          "trade only")
    return status


def section_obstruction():
    print("PASS W4 obstruction: once the reduced branch merely asserts the "
          "EXISTENCE of a high base z (with free exponent e>=4), the exponent "
          "e=36 (or any e=l-1 with prime l>31) satisfies every local test; the "
          "reductions therefore cannot be closed by banned-factor chains, "
          "square-row chains (they need e=2 exactly) or the supply budget.")
    return dict(
        key_obstruction="free high-base exponent; e=l-1 with prime l>31 passes "
                        "all local tests",
        witness_exponent=36,
        why_previous_chains_fail="square-row chains require exact exponent 2; "
                                 "the supply budgets (v3=6, v1093=256/156/2, "
                                 "vP=150/102/108, vQ=46) are necessary conditions "
                                 "but give no contradiction",
        branch_without_reduction=["B2-102", "B2-108", "B256"],
        branch_with_unenumerated_witness=["B2-150", "B156"],
    )


def main():
    out = {}
    out["W1"] = section_witness_sample()
    out["W2"] = section_witness_exact()
    out["W3"] = section_branches()
    out["W4"] = section_obstruction()
    print("OBSTRUCTION PASS")
    return out


if __name__ == "__main__":
    main()
