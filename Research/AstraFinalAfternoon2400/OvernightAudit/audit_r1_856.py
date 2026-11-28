#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent from-scratch audit of R1: Research/AstraFinalAfternoon2400/Overnight3-856.

Auditor: auditor-one (task-9).  This script was written WITHOUT importing or
reading any builder/discovery code of the worker.  It reads only
certificate.json (as the set of CLAIMS to be checked) and REPORT.md is read
separately for the honesty/scope statements.

It recomputes, with its own arithmetic:
  * Q_s = 2*3^s - 1 for s = 680..856, Q_s+1 = 2*3^s, Q_s = 1 mod 4, 1 < Q_s < 10^2400;
  * the four congruence proper-factor families from the orders of 3 mod p, and
    the exact congruence 2*3^e = 1 (mod p);
  * the union / overlap / complement of the families;
  * each certificate record of the 87 complement indices: exact divisor plus
    determininistic primality (Miller-Rabin bases 2..37, valid below
    3.317e24, plus trial division), or a base-2 Fermat compositeness witness;
  * total coverage of all 177 indices and the declared counts.

Run (required flags):
    python -I -S -B -X int_max_str_digits=0 audit_r1_856.py <path-to-certificate.json>

Exit status 0 iff every independent check passes.
"""

import hashlib
import json
import math
import sys

LO, HI = 680, 856
BUDGET = 10 ** 2400

# deterministic Miller-Rabin, valid for n < 3,317,044,064,679,887,385,961,981
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(n):
    """Deterministic primality for n < 3.317e24 (all targets here are < 2^64)."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 2:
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


def multiplicative_order(a, p):
    """Order of a modulo the prime p, by brute force (small p only)."""
    x, o = a % p, 1
    while x != 1:
        x = x * a % p
        o += 1
        if o > p:
            raise AssertionError("no order")
    return o


class Audit:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def sec(self, title):
        print("\n== %s ==" % title)

    def check(self, cond, msg, detail=""):
        if cond:
            self.passed += 1
            print("  [PASS] %s" % msg)
        else:
            self.failed.append((msg, detail))
            print("  [FAIL] %s   %s" % (msg, detail))


A = Audit()


def Q(s):
    return 2 * 3 ** s - 1


def main(argv):
    if len(argv) < 2:
        print("usage: audit_r1_856.py <certificate.json>")
        return 2
    cert_path = argv[1]
    with open(cert_path, "rb") as fh:
        raw = fh.read()
    cert = json.loads(raw.decode("utf-8"))
    print("audit of certificate: %s" % cert_path)
    print("certificate sha256  : %s" % hashlib.sha256(raw).hexdigest())

    # ---------------------------------------------------------------- A. integer object
    A.sec("A  the integer Q_s = 2*3^s - 1 on the whole window")
    window = list(range(LO, HI + 1))
    A.check(len(window) == 177, "window [%d,%d] has 177 integers" % (LO, HI))
    A.check(LO == 680 and HI == 856,
            "scope: s_lo=680 s_hi=856 (theory input window, see receipt)")
    for s in window:
        q = Q(s)
        A.check(q + 1 == 2 * 3 ** s, "s=%d: Q_s + 1 == 2*3^s" % s)
        A.check(q % 4 == 1, "s=%d: Q_s = 1 mod 4 (Euler-prime residue)" % s)
        A.check(1 < q < BUDGET, "s=%d: 1 < Q_s < 10^2400" % s)
        A.check(q % 2 == 1, "s=%d: Q_s odd (gcd(2,Q_s)=1)" % s)
        A.check(q % 3 == 2, "s=%d: Q_s = 2 mod 3 (external-Euler residue)" % s)

    # ------------------------------------------------- B. families from first principles
    A.sec("B  the four proper-factor families re-derived from ord_p(3)")
    cert_fams = {f["id"]: f for f in cert.get("families", [])}
    A.check(set(cert_fams) == {"F1", "F2", "F3", "F4"},
            "certificate carries exactly families F1..F4")
    claimed = {"F1": (5, 1, 4), "F2": (7, 4, 6), "F3": (23, 4, 11), "F4": (31, 6, 30)}
    derived = {}
    for fid, (p, res, mod) in claimed.items():
        A.check(is_prime(p), "%s: claimed divisor %d is prime" % (fid, p))
        true_order = multiplicative_order(3, p)
        A.check(true_order == mod,
                "%s: ord_%d(3) = %d (claimed %d)" % (fid, p, true_order, mod))
        A.check(pow(3, mod, p) == 1, "%s: 3^%d = 1 mod %d" % (fid, mod, p))
        # locate the unique residue e in [0,ord) with 2*3^e = 1 mod p
        residues = [e for e in range(true_order) if (2 * pow(3, e, p) - 1) % p == 0]
        A.check(residues == [res],
                "%s: unique e in [0,%d) with 2*3^e = 1 mod %d is %r (claimed %d)"
                % (fid, true_order, p, residues, res))
        A.check((2 * pow(3, res, p) - 1) % p == 0,
                "%s: exact congruence 2*3^%d = 1 mod %d" % (fid, res, p))
        members = [s for s in window if s % mod == res]
        derived[fid] = {"prime": p, "modulus": mod, "residue": res,
                        "order_of_3": true_order, "members": members}
        # every member really has p | Q_s, and p is a strict divisor
        for s in members:
            q = Q(s)
            A.check(q % p == 0, "%s: %d | Q_%d exactly" % (fid, p, s))
            A.check(1 < p < q, "%s: 1 < %d < Q_%d (proper divisor)" % (fid, p, s))
        A.check(len(members) > 0, "%s: nonempty in window" % fid)
        # compare with certificate's stored family block
        cf = cert_fams[fid]
        A.check((cf.get("prime"), cf.get("modulus"), cf.get("residue"),
                 cf.get("order_of_3")) == (p, mod, res, true_order),
                "%s: certificate family data (prime,modulus,residue,order) matches"
                % fid)
        A.check(sorted(cf.get("members", [])) == sorted(members),
                "%s: certificate member list equals independent list (%d members)"
                % (fid, len(members)))

    A.sec("C  union, overlaps, complement")
    sets = {fid: set(d["members"]) for fid, d in derived.items()}
    union = set().union(*sets.values())
    complement = [s for s in window if s not in union]
    A.check(len(union) == 90, "union of the four families has 90 indices")
    A.check(len(complement) == 87, "complement inside [680,856] has 87 indices")
    A.check(len(sets["F1"] | sets["F2"] | sets["F3"] | sets["F4"]) == 90,
            "union size recomputed as |F1 u F2 u F3 u F4| = 90")
    A.check(not (sets["F1"] & sets["F2"]), "F1 n F2 = empty (parity)")
    A.check(len(sets["F1"] & sets["F3"]) == 4,
            "|F1 n F3| = 4 (got %d)" % len(sets["F1"] & sets["F3"]))
    A.check(len(sets["F2"] & sets["F3"]) == 2,
            "|F2 n F3| = 2 (got %d)" % len(sets["F2"] & sets["F3"]))
    A.check(len(sets["F4"] & (sets["F1"] | sets["F2"] | sets["F3"])) == 0,
            "F4 disjoint from F1,F2,F3")
    A.check(len(sets["F1"]) == 44 and len(sets["F2"]) == 30 and len(sets["F3"]) == 16
            and len(sets["F4"]) == 6,
            "family sizes 44/30/16/6 (raw member counts)")
    A.check(sorted(union) == sorted(cert.get("family_covered", [])),
            "certificate family_covered equals independently computed union")
    A.check(complement == cert.get("remaining", []),
            "certificate remaining equals independently computed complement (as list)")

    # ------------------------------------------------------ D. the 87 certificate records
    A.sec("D  the 87 complement records: one per index, no hole, no duplicate")
    recs = {}
    dup = []
    for r in cert.get("records", []):
        s = r.get("s")
        if s in recs:
            dup.append(s)
        recs[s] = r
    A.check(not dup, "no duplicate record index (duplicates: %r)" % dup)
    A.check(sorted(recs) == complement, "records cover exactly the 87 complement indices")
    A.check(len(cert.get("records", [])) == 87, "exactly 87 records present")

    A.sec("E  all 177 indices: independent compositeness proofs")
    n_div = n_ferm = n_wit = 0
    for s in complement:
        r = recs[s]
        q = Q(s)
        d = r.get("divisor")
        proved = False
        if d is not None:
            A.check(isinstance(d, int) and not isinstance(d, bool),
                    "s=%d: divisor is an integer" % s)
            A.check(1 < d < q, "s=%d: 1 < d < Q_s (strict divisor)" % s)
            A.check(q % d == 0, "s=%d: Q_s mod d == 0 (exact divisibility)" % s)
            A.check(is_prime(d), "s=%d: divisor %d is prime (det. MR/trial)" % (s, d))
            A.check(d.bit_length() <= 64,
                    "s=%d: divisor %d has %d <= 64 bits" % (s, d, d.bit_length()))
            n_div += 1
            proved = True
        a = r.get("fermat_base")
        A.check(a is not None, "s=%d: a Fermat base is recorded" % s)
        if a is not None:
            A.check(isinstance(a, int) and not isinstance(a, bool) and 2 <= a < q,
                    "s=%d: Fermat base is an integer with 2 <= a < Q_s" % s)
            A.check(math.gcd(a, q) == 1, "s=%d: gcd(base,Q_s) == 1" % s)
            A.check(pow(a, q - 1, q) != 1,
                    "s=%d: Fermat witness 2^(Q_s-1) != 1 mod Q_s" % s)
            n_ferm += 1
            if d is None:
                n_wit += 1
            proved = True
        A.check(proved, "s=%d: record carries at least one valid compositeness proof" % s)
    A.check(n_div == 81, "81 explicit strict prime divisors (got %d)" % n_div)
    A.check(n_ferm == 87, "87 valid Fermat witnesses (got %d)" % n_ferm)
    A.check(n_wit == 6, "6 Fermat-only records (got %d)" % n_wit)

    counts = cert.get("counts", {})
    A.check(counts.get("indices") == 177, "declared indices=177")
    A.check(counts.get("family_covered") == 90, "declared family_covered=90")
    A.check(counts.get("remaining") == 87, "declared remaining=87")
    A.check(counts.get("remaining_with_explicit_divisor") == n_div,
            "declared explicit-divisor count matches recomputation (%d)" % n_div)
    A.check(counts.get("remaining_fermat_only") == 87 - n_div,
            "declared fermat-only count matches recomputation (%d)" % (87 - n_div))

    A.sec("F  end-to-end: all 177 Q_s proved composite")
    # every s in window is covered either by a family divisor or by its record;
    # re-evaluate the chosen proof directly from the integers.
    all_ok = True
    for s in window:
        q = Q(s)
        ok = False
        for fid, d in derived.items():
            if s in set(d["members"]) and q % d["prime"] == 0 and 1 < d["prime"] < q:
                ok = True
                break
        if not ok:
            r = recs.get(s)
            if r is not None:
                d = r.get("divisor")
                if d is not None and 1 < d < q and q % d == 0 and is_prime(d):
                    ok = True
                a = r.get("fermat_base")
                if a is not None and math.gcd(a, q) == 1 and pow(a, q - 1, q) != 1:
                    ok = True
        if not ok:
            all_ok = False
            print("  [FAIL] s=%d has no valid compositeness proof" % s)
    A.check(all_ok, "every one of the 177 integers Q_s is composite (proved)")

    # --------------------------------------------------------------- G. honesty of scope
    A.sec("G  honesty of the declared scope")
    statement = cert.get("statement", "")
    scope = cert.get("scope", {})
    conc = scope.get("conclusion", "")
    A.check("does not close" in statement.lower() and "shard" in statement.lower(),
            "certificate statement explicitly disclaims key/shard closure")
    A.check(scope.get("multiplier_m") == 1,
            "scope multiplier_m = 1 (single multiplier only)")
    A.check(scope.get("euler_role") == "external Euler prime, alpha = 1",
            "scope restricted to external Euler, alpha = 1")
    A.check((scope.get("s_lo"), scope.get("s_hi")) == (LO, HI),
            "scope window is exactly [680,856]")
    A.check("close" not in conc.lower(),
            "scope conclusion makes no key/shard closure claim")
    A.check("conditional" in conc.lower() or "conditional" in statement.lower(),
            "scope conclusion is flagged conditional on the cited theory window")

    print("\n" + "=" * 72)
    if A.failed:
        print("AUDIT R1: FAIL  (%d checks passed, %d failed)"
              % (A.passed, len(A.failed)))
        for msg, det in A.failed:
            print("  FAIL: %s   %s" % (msg, det))
        return 1
    print("AUDIT R1: ALL %d INDEPENDENT CHECKS PASSED" % A.passed)
    print("meaning: certificate.json is arithmetically correct; the honest scope")
    print("(m=1, external Euler, alpha=1, 680<=s<=856; no key/shard closure) is")
    print("what the report claims.  The theory window itself is a separate input.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
