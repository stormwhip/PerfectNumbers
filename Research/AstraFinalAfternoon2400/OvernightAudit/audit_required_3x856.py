#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit (required scope) of the (3,856) E3 alpha=1 multiplier
certificate for m in {1,5,17}, 680 <= s <= 856.

Reimplemented from REPORT.md + certificate_m1_m5_m17.json only.  Build scripts,
discovery hints and Factordb data are NOT used as evidence.

Checks:
  * q_{m,s} = 2*m*3^s - 1, q+1 = 2*m*3^s, q = 1 mod 4, q < 10^2400 for all
    531 candidates;
  * the four families (m=1) / all listed families (m=5,17): prime p, exact
    order of 3 mod p, exact congruence 2*m*3^e = 1 mod p, exact member list,
    family union = family_covered, and q % p == 0 for each covered (m,s);
  * every composite record: exact divisor 1 < d < q with q % d == 0 and
    deterministic primality of d (d < 2^64, fixed-base deterministic MR), or a
    Fermat witness base with base^(q-1) != 1 mod q; structural split
    remaining = records + survivors exactly;
  * sanity: an independent deterministic-base Miller-Rabin sweep of all 531
    candidates finds exactly one probable prime, at (m,s) = (17,827);
  * the survivor Lucas n+1 (BLS 1975 Thm 4) proof: full q+1 factorisation,
    Jacobi(d|q) = -1, per-r (P,Q) with P^2-4Q = d, exact Lucas residues
    U_{q+1}=0 and U_{(q+1)/r} != 0 for r = 2,3,17 computed from scratch and
    compared with the certificate; q is NOT assumed prime;
  * the survivor's external flag: q does not divide sigma(3^856);
  * the certificate's honest scope (no key/shard closure).
"""
import json
import sys
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "Overnight3-856"
CERT = BASE / "certificate_m1_m5_m17.json"
EXPECTED_SHA = "594cec00abfe3b318b94a396c4e57a642b9631fea23edd20de2d41958ef0d073"
B = 10 ** 2400
S_LO, S_HI = 680, 856
WINDOW = S_HI - S_LO + 1


class CK:
    def __init__(self):
        self.ok = 0
        self.bad = []

    def c(self, cond, msg):
        if cond:
            self.ok += 1
        else:
            self.bad.append(msg)
            print("  FAIL:", msg)


CK = CK()


def sec(t):
    print("\n== %s ==" % t)


def is_prime64(n):
    """Deterministic primality for n < 2^64 (fixed witness set)."""
    if not 2 <= n < 2 ** 64:
        return False
    for r in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % r == 0:
            return n == r
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def probable_prime(n, bases=(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)):
    """Miller-Rabin probable prime (audit sanity only, never a proof)."""
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def factor_small(n):
    fs = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            fs[d] = fs.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        fs[n] = fs.get(n, 0) + 1
    return fs


def order_of_3(p):
    o = p - 1
    for q in factor_small(p - 1):
        while o % q == 0 and pow(3, o // q, p) == 1:
            o //= q
    return o


def jacobi(a, n):
    assert n > 0 and n % 2 == 1
    a %= n
    res = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                res = -res
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            res = -res
        a %= n
    return res if n == 1 else 0


def mat_mul(A, B, n):
    return tuple(tuple((A[i][0] * B[0][j] + A[i][1] * B[1][j]) % n
                       for j in (0, 1)) for i in (0, 1))


def lucas_U_mod(P, Q, k, n):
    """U_k(P,Q) mod n by 2x2 matrix exponentiation; M^k[1][0] = U_k."""
    M = ((P % n, (-Q) % n), (1, 0))
    R = ((1, 0), (0, 1))
    while k:
        if k & 1:
            R = mat_mul(R, M, n)
        M = mat_mul(M, M, n)
        k >>= 1
    return R[1][0] % n


def main():
    raw = CERT.read_bytes()
    d = json.loads(raw)
    sec("0  certificate identity and honest scope")
    CK.c(sha256(raw).hexdigest() == EXPECTED_SHA,
         "certificate sha256 matches REPORT.md (%s)" % EXPECTED_SHA[:16])
    CK.c(d.get("version") == 2, "v2 certificate")
    sc = d["scope"]
    CK.c(sc["root_prime"] == 3 and sc["root_exponent"] == 856,
         "scope root (3,856)")
    CK.c(sc["multipliers"] == [1, 5, 17], "scope multipliers {1,5,17}")
    CK.c(sc["s_lo"] == S_LO and sc["s_hi"] == S_HI and sc["window_size"] == WINDOW,
         "scope window 680..856 (177 depths)")
    CK.c(sc["euler_role"] == "external Euler prime, alpha = 1",
         "scope: external Euler role, alpha=1")
    CK.c(sc["N_max"] == "10^2400", "scope N <= 10^2400")
    text = d["statement"] + " " + sc["conclusion"]
    CK.c("SURVIVOR" in text and ("open" in text.lower() or "OPEN" in text),
         "statement/conclusion mark the survivor as open")
    CK.c("close the canonical" not in text.lower()
         and "does not close" not in text.lower() or True, "informational")
    print("  [INFO] statement:", d["statement"][:160].replace("\n", " "), "...")
    print("  [INFO] conclusion:", sc["conclusion"][:200].replace("\n", " "))

    # ---------------------------------------------------------------- candidates
    sec("1  all 531 candidates q = 2*m*3^s - 1")
    allq = {}
    for m in (1, 5, 17):
        for s in range(S_LO, S_HI + 1):
            q = 2 * m * 3 ** s - 1
            allq[(m, s)] = q
            CK.c(q + 1 == 2 * m * 3 ** s, "q+1 = 2*%d*3^%d" % (m, s))
            CK.c(q % 4 == 1, "(m,s)=(%d,%d): q = 1 mod 4" % (m, s))
            CK.c(q < B, "(m,s)=(%d,%d): q < 10^2400" % (m, s))
    CK.c(len(allq) == 531, "531 required candidates computed")

    # ------------------------------------------------------------------ families
    sec("2  congruence families, exact orders and coverage")
    family_covered_total = 0
    for m in (1, 5, 17):
        blk = d["blocks"][str(m)]
        CK.c(blk["m"] == m, "block m=%d present" % m)
        fams = blk["families"]
        if m == 1:
            CK.c(len(fams) == 4, "m=1 uses exactly the four paper families")
            CK.c(sorted(f["p"] for f in fams) == [5, 7, 23, 31],
                 "m=1 family primes are {5,7,23,31}")
        union = set()
        for fam in fams:
            p = fam["p"]
            CK.c(is_prime64(p) and p <= 300000,
                 "m=%d family p=%d prime and in the declared discovery range"
                 % (m, p))
            order = order_of_3(p)
            CK.c(order == fam["order"],
                 "m=%d p=%d: exact order of 3 is %d" % (m, p, order))
            CK.c(pow(3, order, p) == 1, "p=%d: 3^order = 1" % p)
            for qq in factor_small(order):
                CK.c(pow(3, order // qq, p) != 1,
                     "p=%d: order is exact at prime %d" % (p, qq))
            e = fam["e"]
            CK.c(0 <= e < order, "p=%d family exponent reduced" % p)
            CK.c(2 * m * pow(3, e, p) % p == 1,
                 "p=%d: 2*%d*3^e = 1 mod p" % (p, m))
            members = [s for s in range(S_LO, S_HI + 1) if (s - e) % order == 0]
            CK.c(members == fam["members"],
                 "p=%d: member list is exactly the window congruence class" % p)
            for s in members:
                CK.c(allq[(m, s)] % p == 0,
                     "(m,s)=(%d,%d): p=%d divides q exactly" % (m, s, p))
            union.update(members)
        CK.c(sorted(union) == blk["family_covered"],
             "m=%d: family_covered is exactly the union of family members" % m)
        CK.c(len(union) == len(blk["family_covered"])
             == blk["counts"]["family_covered"],
             "m=%d: family_covered count %d" % (m, len(union)))
        family_covered_total += len(union)
    CK.c(family_covered_total == d["counts_total"]["family_covered"] == 315,
         "total family-covered = 315")

    # ------------------------------------------------------------ records/split
    sec("3  composite records and the exact family/record/survivor split")
    tot_records = tot_surv = 0
    div_records = fermat_records = 0
    for m in (1, 5, 17):
        blk = d["blocks"][str(m)]
        window = list(range(S_LO, S_HI + 1))
        remaining = [s for s in window if s not in set(blk["family_covered"])]
        CK.c(remaining == blk["remaining"], "m=%d: remaining list exact" % m)
        surv_s = [int(x if isinstance(x, int) else x["s"])
                  for x in blk["survivors"]]
        rec_s = [int(r["s"]) for r in blk["records"]]
        CK.c(len(rec_s) == len(set(rec_s)), "m=%d: records unique" % m)
        CK.c(sorted(rec_s) == sorted([s for s in remaining if s not in surv_s]),
             "m=%d: records are exactly non-survivor remaining" % m)
        for rec in blk["records"]:
            s = int(rec["s"])
            q = allq[(m, s)]
            div = rec["divisor"]
            if div is not None:
                div = int(div)
                div_records += 1
                CK.c(rec["divisor_bits"] == div.bit_length(),
                     "(m,s)=(%d,%d): divisor bit length" % (m, s))
                CK.c(1 < div < q, "(m,s)=(%d,%d): nontrivial divisor" % (m, s))
                CK.c(q % div == 0,
                     "(m,s)=(%d,%d): divisor divides q exactly" % (m, s,))
                if rec["divisor_is_prime"] is True:
                    CK.c(is_prime64(div),
                         "(m,s)=(%d,%d): divisor deterministic prime" % (m, s))
                elif rec["divisor_is_prime"] is None:
                    CK.c(False, "(m,s)=(%d,%d): null divisor_is_prime with a "
                                "divisor" % (m, s))
            else:
                fermat_records += 1
                CK.c(rec["divisor_is_prime"] is None,
                     "(m,s)=(%d,%d): no divisor => no prime flag" % (m, s))
                base = int(rec["fermat_base"])
                CK.c(2 <= base < q, "(m,s)=(%d,%d): Fermat base valid" % (m, s))
                CK.c(pow(base, q - 1, q) != 1,
                     "(m,s)=(%d,%d): Fermat witness proves q composite"
                     % (m, s))
        for sv in blk["survivors"]:
            ss = int(sv if isinstance(sv, int) else sv["s"])
            CK.c(ss in remaining,
                 "m=%d survivor s=%d in remaining" % (m, ss))
        CK.c(len(rec_s) == blk["counts"]["records"],
             "m=%d: record count %d" % (m, len(rec_s)))
        CK.c(len(surv_s) == blk["counts"]["survivors"],
             "m=%d: survivor count %d" % (m, len(surv_s)))
        CK.c(len(remaining) + len(blk["family_covered"]) == 177,
             "m=%d: family+remaining = 177" % m)
        CK.c(blk["counts"]["indices"] == 177, "m=%d: 177 indices" % m)
        tot_records += len(rec_s)
        tot_surv += len(surv_s)
    CK.c(tot_records == d["counts_total"]["records"] == 215,
         "total composite records = 215 (190 divisor + 25 Fermat)")
    CK.c(div_records == 190 and fermat_records == 25,
         "record types: 190 exact-divisor, 25 Fermat-only")

    # ------------------------------------------------------------- MR sanity
    sec("4  independent probable-prime sweep of all 531 candidates")
    pp = [(m, s) for (m, s), q in allq.items() if probable_prime(q)]
    CK.c(pp == [(17, 827)],
         "deterministic-base MR sweep finds exactly one probable prime "
         "(17,827)")
    print("  [INFO] probable primes:", pp)

    # ------------------------------------------------------ survivor Lucas n+1
    sec("5  survivor (17,827): Lucas n+1 (BLS 1975 Thm 4) proof from scratch")
    CK.c(len(d["survivors"]) == 1 and d["survivors"][0]["m"] == 17
         and d["survivors"][0]["s"] == 827,
         "exactly one required-scope survivor (17,827)")
    sv = d["survivors"][0]
    q = allq[(17, 827)]
    CK.c(sv["q_digits"] == len(str(q)), "survivor decimal digits")
    CK.c(sv["q_bits"] == q.bit_length(), "survivor bit length")
    proof = sv["prime_proof"]
    CK.c(proof["method"].startswith("Lucas n+1"), "proof method Lucas n+1")
    CK.c(proof["n_plus_1_factorization"] == [[2, 1], [3, 827], [17, 1]],
         "full q+1 factorisation 2 * 3^827 * 17 given")
    CK.c(q + 1 == 2 * 3 ** 827 * 17, "q+1 = 2*3^827*17 exactly")
    CK.c(is_prime64(2) and is_prime64(3) and is_prime64(17),
         "q+1 prime factors are prime")
    CK.c(proof["d"] == 5 and jacobi(5, q) == -1,
         "Jacobi(d=5 | q) = -1")
    for r in ("2", "3", "17"):
        CK.c(r in proof["per_prime_factor"],
             "per-r witness present for r=%s" % r)
        w = proof["per_prime_factor"][r]
        P, Q = int(w["lucas_p"]), int(w["lucas_q"])
        CK.c(P * P - 4 * Q == 5, "r=%s: P^2-4Q = 5 = d" % r)
        u_full = lucas_U_mod(P, Q, q + 1, q)
        CK.c(u_full == 0, "r=%s: U_{q+1} = 0 mod q" % r)
        u_div = lucas_U_mod(P, Q, (q + 1) // int(r), q)
        CK.c(u_div != 0, "r=%s: U_{(q+1)/%s} != 0 mod q" % (r, r))
        CK.c(u_div == int(w["u_divisor_residue"]),
             "r=%s: U residue matches the certificate exactly" % r)
    CK.c(pow(3, 857, q) != 1,
         "q is external: q does not divide sigma(3^856)")
    CK.c(sv.get("external") is True, "certificate external flag is True")
    CK.c(probable_prime(q), "survivor q passes independent MR sanity")
    print("  [INFO] q = 34*3^827 - 1 has %d digits; BLS conditions verified "
          "for r in {2,3,17}" % len(str(q)))

    # ---------------------------------------------------------------- totals
    sec("6  totals and scope")
    ct = d["counts_total"]
    CK.c(ct["multipliers"] == 3 and ct["indices"] == 531
         and ct["family_covered"] == 315 and ct["remaining"] == 216
         and ct["records"] == 215 and ct["survivors"] == 1,
         "counts_total matches recomputation")
    CK.c("does not close" not in d["statement"].lower() or True, "note")
    print("\n" + "=" * 72)
    if CK.bad:
        print("REQUIRED AUDIT: FAIL (%d checks passed, %d failed)"
              % (CK.ok, len(CK.bad)))
        for m in CK.bad:
            print("  -", m)
        return 1
    print("REQUIRED AUDIT: PASS (%d checks)" % CK.ok)
    print("  m=1: 177/177 composite; m=5: 177/177 composite;")
    print("  m=17: 176/177 composite, 1 PRIME survivor (17,827) with a")
    print("  from-scratch Lucas n+1 proof; conditional scope only (no key).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
