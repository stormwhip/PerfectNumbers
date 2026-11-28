#!/usr/bin/env python3
"""Build the acceptance certificate for the (3,856) E3 alpha=1 m=1 window.

This is a DISCOVERY/GENERATION script (stdlib only is enough, no sympy needed).
The acceptance verifier is verify_certificate.py and must be run as

    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json

The mathematical object.  Theory input (PR #15 branch):
  Research/LiteratureBreakthrough2400/MultiplierWindows.md  (and VerificationPlan.md item 2)
plus the root-3 source windows of
  Research/AstraFinalAfternoon2400/Three/Proof856.md / Proof856Prefix.md / Audit/Root3x856Receipt.md.

For the canonical root (3,856) (3^856 || N, N odd perfect, N <= 10^2400, bans 7,11,13,19,31)
in the E3 domain (external Euler prime q, exponent alpha=1) write
    q + 1 = 2 * 3^s * m,  m odd, gcd(m,6) = 1.
Then q = 2*3^s*m - 1, and v3(sigma(q^1)) = s, so the 3-adic balance of sigma(N)=2N gives
s <= 856.  The two ordinary-emitter source roles force s >= 680 (interior) / s >= 696-699
(exterior); the union window is 680 <= s <= 856, i.e. 177 integers s.

For the short multiplier m = 1 the only possible Euler prime at depth s is

    q_s = 2*3^s - 1 =: Q_s .

So for every s in the window it suffices to prove Q_s COMPOSITE: an Euler prime must be prime.
The theory document explicitly allows a strict divisor 1 < d_s < Q_s with d_s | Q_s
(d_s need not be prime) or a verifiable compositeness witness such as a Fermat witness.

Four congruence proper-factor families cover 90 of the 177 indices:
    s = 1 mod 4  ->  5  | Q_s   (44 members)
    s = 4 mod 6  ->  7  | Q_s   (30 members)
    s = 4 mod 11 -> 23  | Q_s   (16 members, 6 already covered above)
    s = 6 mod 30 -> 31  | Q_s   ( 6 members, disjoint from the previous three)
union = 44 + 30 + 10 + 6 = 90, complement = 87 indices.

For the 87 remaining indices we record (a) explicit prime divisors where cheap search found
them and (b) in every case the base-2 Fermat witness pow(2, Q_s - 1, Q_s) != 1  (Q_s is odd,
hence gcd(2,Q_s)=1, so Fermat's little theorem forces Q_s composite).

Provenance of discovery data:
  factors_local_sieve.json  -- first prime factor p < 10^9 per s, found by scan_factors.cpp
                               (segmented sieve + 2*3^s == 1 mod p test).  Discovery only.
  factors_factordb_hints.json -- factors for further s taken from factordb API queries
                               (http://factordb.com/api?query=2*3^s-1), discovery hints only.
Every recorded divisor is re-divided exactly by this script and by the verifier; no hint is
trusted.  Primality of a recorded divisor is decided by deterministic Miller-Rabin for n < 2^64
(bases 2,3,5,7,11,13,17,19,23,29,31,37 are deterministic below 3.317e24).
"""
import json, sys, math
from datetime import datetime, timezone

LO, HI = 680, 856
BUDGET = 10 ** 2400
FAMILIES = [
    dict(id="F1", prime=5,  modulus=4,  residue=1, order_of_3=4),
    dict(id="F2", prime=7,  modulus=6,  residue=4, order_of_3=6),
    dict(id="F3", prime=23, modulus=11, residue=4, order_of_3=11),
    dict(id="F4", prime=31, modulus=30, residue=6, order_of_3=30),
]
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(n: int) -> bool:
    """Deterministic for n < 3.317e24 (in particular for every n < 2^64)."""
    if n < 2:
        return False
    for p in MR_BASES:
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in MR_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def Q(s: int) -> int:
    return 2 * 3 ** s - 1


def main() -> int:
    S = list(range(LO, HI + 1))
    assert len(S) == 177

    # --- four congruence families, derived by direct congruence test -------------------
    fams = []
    for f in FAMILIES:
        members = [s for s in S if s % f["modulus"] == f["residue"]]
        # congruence-level proof data
        assert pow(3, f["order_of_3"], f["prime"]) == 1
        assert (2 * pow(3, f["residue"], f["prime"]) - 1) % f["prime"] == 0
        assert is_prime(f["prime"])
        for s in members:                      # exact integer re-division
            assert Q(s) % f["prime"] == 0, (f, s)
            assert f["prime"] < Q(s)
        fams.append(dict(f, members=members))
    covered = sorted({s for f in fams for s in f["members"]})
    remaining = [s for s in S if s not in set(covered)]
    assert len(covered) == 90, len(covered)
    assert len(remaining) == 87, len(remaining)

    # --- discovery data: explicit prime divisors where available ----------------------
    local = {int(k): int(v) for k, v in json.load(open("factors_local_sieve.json")).items()}
    hints_raw = json.load(open("factors_factordb_hints.json"))
    hints = {int(k): [int(x) for x in v] for k, v in hints_raw["factors"].items()}
    assert hints_raw["provenance"].startswith("factordb")

    records = []
    n_div = 0
    for s in remaining:
        q = Q(s)
        divisor = None
        provenance = None
        if s in local:
            d = local[s]
            assert 1 < d < q and q % d == 0
            divisor, provenance = d, "local segmented sieve, p < 10^9 (discovery only)"
        elif s in hints:
            for d in hints[s]:
                if 1 < d < q and q % d == 0:
                    divisor, provenance = d, "factordb API hint, re-divided exactly in-repo"
                    break
        # compositeness witness: base-2 Fermat test (Q is odd, so gcd(2,Q)=1)
        assert math.gcd(2, q) == 1
        assert pow(2, q - 1, q) != 1, ("base-2 Fermat witness unexpectedly PASSED", s)
        rec = {
            "s": s,
            "Q_s_decimal_digits": len(str(q)),
            "divisor": divisor,
            "divisor_bits": None if divisor is None else divisor.bit_length(),
            "divisor_is_prime": None if divisor is None else bool(is_prime(divisor)),
            "divisor_provenance": provenance,
            "fermat_base": 2,
        }
        if divisor is not None:
            n_div += 1
            assert rec["divisor_is_prime"] is True, (s, divisor)  # all recovered factors are prime
        records.append(rec)

    cert = {
        "schema": "opn-root3-856-e3-alpha1-m1-window-cert",
        "version": 1,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "statement": (
            "For the canonical root (3,856) (3^856 || N, N odd perfect, N <= 10^2400, banned "
            "7,11,13,19,31) in the E3 domain (external Euler prime q, alpha=1), every depth "
            "680 <= s = v3(q+1) <= 856 with short multiplier m = 1 gives the only candidate "
            "Euler prime q_s = Q_s = 2*3^s - 1, and Q_s is composite for all 177 values of s. "
            "Hence this window contributes no external-Euler alpha=1 m=1 Euler prime. "
            "This does NOT close (3,856) and does NOT close any canonical shard."
        ),
        "scope": {
            "root_prime": 3,
            "root_exponent": 856,
            "euler_role": "external Euler prime, alpha = 1",
            "multiplier_m": 1,
            "s_lo": LO,
            "s_hi": HI,
            "window_size": 177,
            "N_max": "10^2400",
            "integer": "Q_s = 2*3^s - 1 = q_s, the candidate Euler prime",
            "derivation": (
                "q+1 = 2*3^s*m with m odd, gcd(m,6)=1; m=1 gives q_s = 2*3^s-1 and "
                "v3(q_s+1)=s; the exponent window 680<=s<=856 is the theory input of "
                "MultiplierWindows.md / VerificationPlan.md item 2 (union of the two "
                "ordinary-emitter source roles, with s<=856 from v3(sigma(N))=v3(2N)=856 "
                "and s>=680 from the Proof856 / Proof856Prefix source-role size bounds)."
            ),
            "conclusion": (
                "Q_s is composite for every s in [680,856]; therefore q_s is not prime and "
                "cannot be the Euler prime. Conditional only on the cited theory window."
            ),
        },
        "families": fams,
        "family_covered": covered,
        "remaining": remaining,
        "counts": {
            "indices": 177,
            "family_covered": len(covered),
            "remaining": len(remaining),
            "remaining_with_explicit_divisor": n_div,
            "remaining_fermat_only": len(remaining) - n_div,
        },
        "records": records,
    }
    with open("certificate.json", "w") as fh:
        json.dump(cert, fh, indent=1)
        fh.write("\n")
    print("wrote certificate.json")
    print("indices", len(S), "family_covered", len(covered), "remaining", len(remaining))
    print("explicit divisors", n_div, "fermat-only", len(remaining) - n_div)
    print("family sizes", [(f["id"], len(f["members"])) for f in fams])
    return 0


if __name__ == "__main__":
    sys.exit(main())
