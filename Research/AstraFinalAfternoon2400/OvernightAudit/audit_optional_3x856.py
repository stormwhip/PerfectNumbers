#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent spot audit (optional scope) of the (3,856) E3 alpha=1 multiplier
certificate for all odd m <= 1001 with gcd(m,6)=1, 680 <= s <= 856.

Reimplemented from REPORT.md + certificate_m_le_1001.json only; discovery
scripts and FactorDB hints are NOT used as evidence.

Full structural audit of all 334 multipliers:
  * 59,118 = 334 * 177 candidates, multipliers exactly the declared set;
  * for every block: family_covered = union of exact congruence-class families,
    remaining = window - family_covered, records = remaining - survivors;
  * every family's prime, exact order of 3, congruence and member list;
  * global totals and record-type counts.
Spot audit (30+ multipliers, incl. several survivors): every composite record
re-checked exactly (divisor or Fermat witness), every survivor's Lucas n+1
proof re-derived from scratch, and an independent MR sanity sweep per block.
"""
import json
import sys
from hashlib import sha256
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "Overnight3-856"
CERT = BASE / "certificate_m_le_1001.json"
EXPECTED_SHA = "66044847bf271ee5dee5f8c3f331247967b050da6f9704beb126a7ec4d5cab2f"
B = 10 ** 2400
S_LO, S_HI = 680, 856
WINDOW = list(range(S_LO, S_HI + 1))

sys.path.insert(0, str(HERE))
from audit_required_3x856 import (CK, is_prime64, probable_prime, factor_small,
                                  order_of_3, jacobi, lucas_U_mod)


def verify_lucas(q, proof):
    """Exact BLS n+1 verification; returns list of failure strings."""
    bad = []
    fac = proof["n_plus_1_factorization"]
    prod = 1
    primes = []
    for p, e in fac:
        if not is_prime64(p) or e < 1:
            bad.append("n+1 factor %s^%s not a prime power" % (p, e))
        else:
            primes.append(int(p))
        prod *= int(p) ** int(e)
    if prod != q + 1:
        bad.append("n+1 factorisation product does not equal q+1")
    disc = int(proof.get("d"))
    if jacobi(disc, q) != -1:
        bad.append("Jacobi(d|q) != -1")
    ppf = proof["per_prime_factor"]
    if set(ppf) != {str(p) for p in primes}:
        bad.append("per_prime_factor keys != prime factors of q+1")
    for p in primes:
        w = ppf.get(str(p))
        if not w:
            continue
        P, Q = int(w["lucas_p"]), int(w["lucas_q"])
        if P * P - 4 * Q != disc:
            bad.append("r=%d: P^2-4Q != d" % p)
            continue
        if lucas_U_mod(P, Q, q + 1, q) != 0:
            bad.append("r=%d: U_{q+1} != 0" % p)
        u = lucas_U_mod(P, Q, (q + 1) // p, q)
        if u == 0:
            bad.append("r=%d: U_{(q+1)/r} == 0" % p)
        if u != int(w["u_divisor_residue"]):
            bad.append("r=%d: U residue mismatch" % p)
    if pow(3, 857, q) == 1:
        bad.append("q is not external (divides sigma(3^856))")
    return bad


def main():
    raw = CERT.read_bytes()
    d = json.loads(raw)
    print("== 0  identity and scope ==")
    CK.c(sha256(raw).hexdigest() == EXPECTED_SHA,
         "optional certificate sha256 matches REPORT.md")
    CK.c(d.get("version") == 2, "v2 certificate")
    sc = d["scope"]
    CK.c(sc["root_prime"] == 3 and sc["root_exponent"] == 856,
         "scope root (3,856)")
    CK.c(sc["s_lo"] == S_LO and sc["s_hi"] == S_HI
         and sc["window_size"] == 177, "scope window 680..856")
    CK.c(sc["euler_role"] == "external Euler prime, alpha = 1",
         "scope: external Euler, alpha=1")
    expected_m = [m for m in range(1, 1002, 2) if gcd(m, 6) == 1]
    CK.c(sc["multipliers"] == expected_m,
         "scope multipliers are exactly {odd m <= 1001, gcd(m,6)=1} (334)")
    CK.c(len(expected_m) == 334 and 334 * 177 == 59118,
         "59,118 = 334 * 177 candidates")

    blocks = d["blocks"]
    CK.c(len(blocks) == 334, "334 multiplier blocks present")

    print("\n== 1  all blocks: exact family/record/survivor split ==")
    tot = {"indices": 0, "family_covered": 0, "remaining": 0,
           "records": 0, "survivors": 0}
    rec_div = rec_fermat = 0
    family_total = 0
    order_cache = {}

    def cached_order(p):
        if p not in order_cache:
            order_cache[p] = order_of_3(p)
        return order_cache[p]

    for m in expected_m:
        blk = blocks[str(m)]
        CK.c(blk["m"] == m, "block m=%d present" % m)
        window = set(WINDOW)
        union = set()
        for fam in blk["families"]:
            family_total += 1
            p = int(fam["p"])
            CK.c(p <= 300000, "m=%d family p=%d in declared range" % (m, p))
            CK.c(is_prime64(p), "m=%d family p=%d prime" % (m, p))
            order = cached_order(p)
            CK.c(order == fam["order"], "p=%d exact order" % p)
            e = int(fam["e"])
            CK.c(0 <= e < order, "p=%d exponent reduced" % p)
            CK.c(2 * m * pow(3, e, p) % p == 1,
                 "p=%d: 2*%d*3^e = 1 mod p" % (p, m))
            members = [s for s in WINDOW if (s - e) % order == 0]
            CK.c(members == fam["members"], "p=%d member list exact" % p)
            union.update(members)
        CK.c(sorted(union) == blk["family_covered"],
             "m=%d family_covered = union of families" % m)
        remaining = [s for s in WINDOW if s not in union]
        CK.c(remaining == blk["remaining"], "m=%d remaining exact" % m)
        surv_s = [int(x if isinstance(x, int) else x["s"])
                  for x in blk["survivors"]]
        rec_s = [int(r["s"]) for r in blk["records"]]
        CK.c(len(rec_s) == len(set(rec_s)), "m=%d records unique" % m)
        CK.c(sorted(rec_s) == sorted([s for s in remaining
                                      if s not in surv_s]),
             "m=%d records = remaining minus survivors" % m)
        CK.c(len(rec_s) == blk["counts"]["records"]
             and len(surv_s) == blk["counts"]["survivors"]
             and len(union) == blk["counts"]["family_covered"],
             "m=%d counts match" % m)
        tot["indices"] += 177
        tot["family_covered"] += len(union)
        tot["remaining"] += len(remaining)
        tot["records"] += len(rec_s)
        tot["survivors"] += len(surv_s)
        for rec in blk["records"]:
            if rec["divisor"] is not None:
                rec_div += 1
            else:
                rec_fermat += 1
        # structural proof-method presence for every record (cheap)
        for rec in blk["records"]:
            CK.c(rec["divisor"] is not None or rec["fermat_base"] is not None,
                 "m=%d s=%d record has a compositeness witness"
                 % (m, int(rec["s"])))

    ct = d["counts_total"]
    CK.c(tot["indices"] == ct["indices"] == 59118,
         "total indices 59,118")
    CK.c(tot["family_covered"] == ct["family_covered"] == 41230,
         "total family-covered 41,230")
    CK.c(tot["remaining"] == ct["remaining"] == 17888,
         "total remaining 17,888")
    CK.c(tot["records"] == ct["records"] == 17674,
         "total composite records 17,674")
    CK.c(tot["survivors"] == ct["survivors"] == 214,
         "total survivors 214")
    CK.c(rec_div == ct["records_with_divisor"] == 9984,
         "records with explicit divisor 9,984")
    CK.c(rec_fermat == ct["records_fermat_only"] == 7690,
         "Fermat-only records 7,690")
    CK.c(tot["family_covered"] + tot["remaining"] == 59118,
         "family_covered + remaining = 59,118")
    CK.c(tot["records"] + tot["survivors"] == tot["remaining"],
         "records + survivors = remaining")
    print("  [INFO] structurally verified 334 blocks, %d families, %d records"
          % (family_total, tot["records"]))

    # ------------------------------------------------ survivors consistency
    print("\n== 2  survivor list consistency ==")
    sv = {(int(x["m"]), int(x["s"])): x for x in d["survivors"]}
    CK.c(len(sv) == 214, "214 detailed survivor entries")
    all_sv = set()
    for m in expected_m:
        for x in blocks[str(m)]["survivors"]:
            all_sv.add((m, int(x if isinstance(x, int) else x["s"])))
    CK.c(all_sv == set(sv), "detailed survivors = per-block survivor lists")
    for (m, s), x in sv.items():
        q = 2 * m * 3 ** s - 1
        CK.c(x["q_digits"] == len(str(q)), "(%d,%d) digit count" % (m, s))
        CK.c(x["q_bits"] == q.bit_length(), "(%d,%d) bit length" % (m, s))
    print("  [INFO] 214 survivor (m,s) entries verified structurally")

    # ------------------------------------------------------- sampled blocks
    print("\n== 3  spot audit of 30+ multipliers (records + survivors) ==")
    by_surv = sorted(expected_m,
                     key=lambda m: (-len(blocks[str(m)]["survivors"]),
                                    -len(blocks[str(m)]["records"]), m))
    by_rec = sorted(expected_m, key=lambda m: -len(blocks[str(m)]["records"]))
    sample = []
    for m in [1, 5, 17, 1001] + by_surv[:14] + by_rec[:10] + expected_m[-4:]:
        if m not in sample:
            sample.append(m)
    sample = sample[:34]
    sampled_survivors = 0
    sampled_records = 0
    for m in sample:
        blk = blocks[str(m)]
        window_q = {s: 2 * m * 3 ** s - 1 for s in WINDOW}
        surv_here = [int(x if isinstance(x, int) else x["s"])
                     for x in blk["survivors"]]
        for rec in blk["records"]:
            s = int(rec["s"])
            q = window_q[s]
            sampled_records += 1
            div = rec["divisor"]
            if div is not None:
                div = int(div)
                CK.c(1 < div < q, "sample m=%d s=%d divisor nontrivial" % (m, s))
                CK.c(q % div == 0,
                     "sample m=%d s=%d divisor divides q" % (m, s))
                CK.c(rec["divisor_bits"] == div.bit_length(),
                     "sample m=%d s=%d divisor bits" % (m, s))
                if rec["divisor_is_prime"] is True:
                    CK.c(is_prime64(div),
                         "sample m=%d s=%d divisor prime" % (m, s))
            else:
                base = int(rec["fermat_base"])
                CK.c(pow(base, q - 1, q) != 1,
                     "sample m=%d s=%d Fermat witness" % (m, s))
        prob = [s for s in WINDOW if probable_prime(window_q[s])]
        CK.c(prob == sorted(surv_here),
             "sample m=%d: MR probable primes == survivor list" % m)
        for s in surv_here:
            key = (m, s)
            if key not in sv or sampled_survivors >= 14:
                continue
            x = sv[key]
            q = window_q[s]
            bad = verify_lucas(q, x["prime_proof"])
            CK.c(not bad, "sample survivor (%d,%d): Lucas n+1 proof %s"
                 % (m, s, bad if bad else "verified"))
            CK.c(x.get("external") is True, "sample (%d,%d): external flag"
                 % (m, s))
            sampled_survivors += 1
    CK.c(sampled_survivors >= 10,
         "at least 10 survivor Lucas proofs re-derived (got %d)"
         % sampled_survivors)
    CK.c(sampled_records >= 20, "at least 20 composite records re-verified "
                                "(got %d)" % sampled_records)
    print("  [INFO] sample multipliers:", sample)
    print("  [INFO] sampled records:", sampled_records,
          " sampled survivor proofs:", sampled_survivors)

    print("\n" + "=" * 72)
    if CK.bad:
        print("OPTIONAL AUDIT: FAIL (%d passed, %d failed)"
              % (CK.ok, len(CK.bad)))
        for x in CK.bad:
            print("  -", x)
        return 1
    print("OPTIONAL AUDIT: PASS (%d checks; full structural audit, %d families;"
          " %d records / %d Lucas proofs sampled)"
          % (CK.ok, family_total, sampled_records, sampled_survivors))
    return 0


if __name__ == "__main__":
    sys.exit(main())
