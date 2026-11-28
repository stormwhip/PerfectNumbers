#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify31_268c.py -- independent stdlib-only verifier for the second-high-base
attempt on the canonical (31,268) first-fiber survivors.

It re-derives from scratch:
  * the candidate set S and paid-cost boundaries of the previous step;
  * the exact 24,492 H>=4 and 205 H=3 survivor objects;
  * the obstruction checks: for every survivor pair, the sigma-product rows
        sigma(31^268)*sigma(r^b) = 3229*A*sigma(r^b)
        sigma(3229^102)*sigma(r^b) = C*sigma(r^b)
    already divide LB(r,b) = D*r^b*lcm(X,sigma(r^b)), so a second sigma row adds
    no unconditional mass; and the second-row base value has no fixed divisor
    common to all admissible primes (hypothesis O2, proof in REPORT);
  * the exact conditional refinements:
        e3 >= 4  => 81 | N,   H>=4 survivor set shrinks to 24,446,
        e3 = 2   => 117 | N,  H>=4 survivor set shrinks to 24,136,
        e3 = 0   => unchanged 24,492;
    H=3 (3 not| h+1) is unchanged at 205.

Run:
    python -I -S -B -X int_max_str_digits=0 verify31_268c.py [--quiet]
Exit 0 means every machine check passed.  No closure is claimed.
"""
import json
import sys
from hashlib import sha256
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
CERT_PATH = HERE / "certificate_31_268c.json"
PREV_PATH = HERE.parent / "Overnight31-268b" / "certificate_31_268b.json"
QUIET = "--quiet" in sys.argv
for _a in sys.argv[1:]:
    if _a != "--quiet":
        CERT_PATH = Path(_a)

ROOT, V_ROOT = 31, 268
PIVOT, V_PIVOT = 3229, 102
B = 10 ** 2400
BANS = (19, 7, 11)
K = 1700
LENGTH_BANS = (5, 11, 23, 41, 53, 89)
H_MAX = 934
H_MAX_POS_EULER = 212


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def sec(self, t):
        print("\n== %s ==" % t)

    def check(self, cond, msg):
        if cond:
            self.passed += 1
            if not QUIET:
                print("  [PASS] %s" % msg)
        else:
            self.failed.append(msg)
            print("  [FAIL] %s" % msg)


CK = Checker()


def sieve(n):
    bs = bytearray(b"\x01") * (n + 1)
    bs[0] = bs[1] = 0
    i = 2
    while i * i <= n:
        if bs[i]:
            bs[i * i::i] = bytearray(len(bs[i * i::i]))
        i += 1
    return [i for i in range(n + 1) if bs[i]]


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


def factorize(n):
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


def F(x):
    return x * x + x + 1


def sigma(r, b):
    return (r ** (b + 1) - 1) // (r - 1)


def lcm(a, b):
    return a // gcd(a, b) * b


def main():
    cert = json.loads(CERT_PATH.read_bytes())
    prev_raw = PREV_PATH.read_bytes()
    prev = json.loads(prev_raw)

    CK.sec("0  schema, frozen reference and inherited hypotheses")
    CK.check(cert.get("schema") == "overnight31-268c/second-high-base/v1",
             "schema identifier")
    CK.check(cert["frozen_reference"][
        "Overnight31-268b/certificate_31_268b.json"]
        == sha256(prev_raw).hexdigest(),
        "frozen reference hash of the step-13 certificate matches")
    CK.check(cert["scope"]["key"] == [ROOT, V_ROOT]
             and cert["scope"]["first_fiber"] == [PIVOT, V_PIVOT],
             "scope: canonical (31,268), first fiber v_3229=102")
    CK.check("no unconditional new survivor exclusion" in cert["scope"]["result"],
             "scope states: no unconditional new exclusion")
    hyp = [h["id"] for h in cert["hypotheses"]]
    CK.check(hyp == ["S1", "S2", "S3", "S4", "O1", "O2"],
             "inherited hypotheses S1-S4 plus obstruction lemmas O1,O2")

    # ------------------------------------------------------------------
    CK.sec("1  prefix, candidate set and paid-cost boundaries (re-derived)")
    phi = (ROOT ** 269 - 1) // (ROOT - 1)
    CK.check(phi % PIVOT == 0, "3229 divides Phi_269(31)")
    A = phi // PIVOT
    C = (PIVOT ** 103 - 1) // (PIVOT - 1)
    D = A * C
    X = ROOT ** V_ROOT * PIVOT ** V_PIVOT
    CK.check(gcd(X, D) == 1 and X * D > 10 ** 1508,
             "gcd(X,D)=1 and X*D > 10^1508")

    primes = sieve(K)
    primitive = [p for p in primes if p % 2 == 1 and p not in (7, 11, 19, 31)]
    extras = {}
    for x in primitive:
        if x % 3 != 2 or F(x) % 7 == 0 or F(x) % 19 == 0:
            continue
        big = sorted(q for q in factorize(F(x)) if q > K)
        CK.check(len(big) <= 1, "at most one prime factor >1700 in F(%d)" % x)
        for r in big:
            if r != PIVOT:
                extras.setdefault(r, []).append(x)
    S = sorted(set(primitive) | set(extras))
    CK.check(len(primitive) == 261 and len(extras) == 58 and len(S) == 319,
             "candidate set: |P|=261, extras=58, |S|=319")
    CK.check(S == prev["candidate_set"]["S"], "S matches the step-13 certificate")
    CK.check(all(is_prime(r) and r not in (7, 11, 19, 31, PIVOT) for r in S),
             "all candidates prime and not absent/fixed")

    def LB(r, b):
        G = sigma(r, b)
        return D * (r ** b) * ((X * G) // gcd(X, G))

    def bmax_size(r):
        hi = 1
        while r ** hi < B:
            hi *= 2
        lo = hi // 2
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if r ** mid < B:
                lo = mid
            else:
                hi = mid
        b = lo
        if b % 2:
            b -= 1
        return b

    caps = {}
    bmax = {}
    for r in S:
        if r == 3:
            continue
        bm = bmax_size(r)
        bmax[str(r)] = bm
        b = 4
        cap = 0
        while b <= bm and LB(r, b) <= B:
            cap = b
            b += 2
        CK.check(cap >= 4 and LB(r, cap) <= B and LB(r, cap + 2) > B,
                 "r=%d: strict paid-cost boundary cap=%d" % (r, cap))
        caps[str(r)] = cap
    CK.check({int(k): v for k, v in caps.items()}
             == {int(k): v for k, v in cert["base_survivors"]["caps"].items()},
             "paid-cost boundaries match the certificate")
    CK.check({int(k): v for k, v in bmax.items()}
             == {int(k): v for k, v in
                 cert["base_survivors"]["bmax_size"].items()},
             "legal size tails match")

    def legal3(b, h3):
        if b % 2 or b < 4 or b > H_MAX:
            return False
        if h3 and (b + 1) % 3 == 0:
            return False
        return all((b + 1) % q for q in LENGTH_BANS)

    base3 = {}
    for ctx, h3 in (("H4", False), ("H3", True)):
        legal = [b for b in range(4, H_MAX + 1, 2) if legal3(b, h3)]
        alive = [b for b in legal if LB(3, b) <= B]
        base3[ctx] = {"legal": legal, "alive": alive}
    CK.check(base3 == cert["base_survivors"]["base3"],
             "base-3 legal/alive lists match")
    non3_surv = sum((caps[str(r)] - 2) // 2 for r in S if r != 3)
    H4_surv = non3_surv + len(base3["H4"]["alive"])
    H3_surv = len(base3["H3"]["alive"])
    CK.check(non3_surv == 24187 and H4_surv == 24492 and H3_surv == 205,
             "inherited survivors: non3=24187, H4=24492, H3=205")
    CK.check(cert["base_survivors"]["non3_survivor_pairs"] == non3_surv
             and cert["base_survivors"]["H4_survivor_pairs"] == H4_surv
             and cert["base_survivors"]["H3_survivor_pairs"] == H3_surv,
             "certificate inherits the same survivor counts")

    # ------------------------------------------------------------------
    CK.sec("2  obstruction: sigma-product rows are already subsumed by LB")
    cnt = 0
    ok = True
    for r in S:
        if r == 3:
            pairs = [(3, b) for b in base3["H4"]["alive"]]
        else:
            pairs = [(r, b) for b in range(4, caps[str(r)] + 1, 2)]
        for r0, b in pairs:
            G = sigma(r0, b)
            L = LB(r0, b)
            if L % (PIVOT * A * G) or L % (C * G):
                ok = False
            cnt += 1
    CK.check(ok, "for every survivor pair, sigma(31)*sigma(r) and "
                 "sigma(3229)*sigma(r) divide LB(r,b)")
    CK.check(cnt == 24492, "obstruction subsumption checked on all 24492 pairs")
    CK.check(cert["obstruction"]["subsumption_checked_pairs"] == cnt
             and cert["obstruction"]["subsumption_ok"],
             "certificate obstruction record matches")
    CK.check(cert["obstruction"]["second_row_mass_no_universal_divisor"]
             and cert["obstruction"]["second_row_sigma_nonshared_no_bound"],
             "obstruction O2 (no universal second-row divisor / no non-shared "
             "sigma bound) is declared")
    print("  [INFO] obstruction: the second high ordinary row z^(b') can have")
    print("         z^(b') entirely shared with the existing support and its")
    print("         sigma(z^(b')) non-shared part has no certified lower bound;")
    print("         therefore no unconditional improvement over LB(r,b) exists.")

    # ------------------------------------------------------------------
    CK.sec("3  conditional refinement A: e3 >= 4  =>  81 | N")
    capsA = {}
    removedA = []
    for r in S:
        if r == 3:
            continue
        b = caps[str(r)]
        while b >= 4 and lcm(LB(r, b), 81) > B:
            b -= 2
        CK.check(b >= 4 and lcm(LB(r, b), 81) <= B,
                 "r=%d: subcase-A boundary is admissible" % r)
        if b != caps[str(r)]:
            removedA.append([r, caps[str(r)], b])
            CK.check(lcm(LB(r, caps[str(r)]), 81) > B,
                     "r=%d: excluded pair has strict lcm(LB,81) > 10^2400" % r)
        capsA[str(r)] = b
    survA = sum((b - 2) // 2 for b in capsA.values())
    CK.check({int(k): v for k, v in capsA.items()}
             == {int(k): v for k, v in
                 cert["conditional_subcases"]["A"]["caps"].items()},
             "subcase-A paid-cost boundaries match")
    CK.check(removedA == cert["conditional_subcases"]["A"]["removed"],
             "subcase-A removed pair list matches")
    CK.check(len(removedA) == 46 and survA == 24141,
             "subcase A: 46 pairs excluded, 24141 non-3 survivors")
    CK.check(all(lcm(LB(3, b), 81) == LB(3, b)
                 for b in base3["H4"]["alive"]),
             "subcase A: base-3 survivors unchanged (81 already divides LB)")
    CK.check(cert["conditional_subcases"]["A"]["H4_total"] ==
             survA + len(base3["H4"]["alive"]) == 24446,
             "subcase A: H>=4 survivor total 24446")

    # ------------------------------------------------------------------
    CK.sec("4  conditional refinement B: e3 = 2  =>  117 | N")
    capsB = {}
    removedB = []
    for r in S:
        if r == 3:
            continue
        b = caps[str(r)]
        while b >= 4 and lcm(LB(r, b), 117) > B:
            b -= 2
        CK.check(b >= 4 and lcm(LB(r, b), 117) <= B,
                 "r=%d: subcase-B boundary is admissible" % r)
        if b != caps[str(r)]:
            removedB.append([r, caps[str(r)], b])
            CK.check(lcm(LB(r, caps[str(r)]), 117) > B,
                     "r=%d: excluded pair has strict lcm(LB,117) > 10^2400" % r)
        capsB[str(r)] = b
    survB = sum((b - 2) // 2 for b in capsB.values())
    CK.check({int(k): v for k, v in capsB.items()}
             == {int(k): v for k, v in
                 cert["conditional_subcases"]["B"]["caps"].items()},
             "subcase-B paid-cost boundaries match")
    CK.check(removedB == cert["conditional_subcases"]["B"]["removed"],
             "subcase-B removed pair list matches")
    CK.check(len(removedB) == 51 and survB == 24136,
             "subcase B: 51 pairs excluded, 24136 non-3 survivors")
    CK.check(cert["conditional_subcases"]["B"]["H4_total"] == survB == 24136,
             "subcase B: H>=4 survivor total 24136 (witness r=3 impossible "
             "because e3=2 < 4)")

    # ------------------------------------------------------------------
    CK.sec("5  subcase C and the H=3 subdomain are unchanged")
    CK.check(cert["conditional_subcases"]["C"]["H4_total"] == H4_surv,
             "subcase C (3 not dividing N): no fixed extra factor, 24492 "
             "survivors unchanged")
    CK.check(H3_surv == 205
             and cert["H3_subdomain"]["survivors"] == 205,
             "H=3, 3 not|h+1: 205 survivor h values unchanged")
    CK.check(all(lcm(LB(3, b), 81) == LB(3, b)
                 for b in base3["H3"]["alive"]),
             "H=3: 81 gives no gain because LB already contains 3^b")
    CK.check("no second high ordinary base" in cert["H3_subdomain"]["note"],
             "H=3 note: exactly three high bases, no second row")

    # ------------------------------------------------------------------
    CK.sec("6  totals and final map")
    tt = cert["totals"]
    CK.check(tt["unconditional_H4_survivor_pairs"] == 24492
             and tt["new_unconditional_exclusions"] == 0,
             "unconditional map: 24492 H>=4 survivors, 0 new exclusions")
    CK.check(tt["conditional_A_H4_survivor_pairs"] == 24446
             and tt["new_conditional_exclusions_A"] == 46,
             "conditional A map: 24446 survivors, 46 excluded")
    CK.check(tt["conditional_B_H4_survivor_pairs"] == 24136
             and tt["new_conditional_exclusions_B"] == 51,
             "conditional B map: 24136 survivors, 51 excluded")
    CK.check(tt["conditional_C_H4_survivor_pairs"] == 24492
             and tt["H3_survivor_h_values"] == 205,
             "conditional C map unchanged; H=3 unchanged")
    print("  [INFO] map: H>=4 -- e3=0: 24492 survivors; e3=2: 24136;")
    print("         e3>=4: 24446.  H=3, 3 not|h+1: 205 (unchanged).")
    print("  [INFO] no key/shard closure; obstruction documented.")

    print("\n" + "=" * 72)
    if CK.failed:
        print("RESULT: FAIL (%d passed, %d failed)"
              % (CK.passed, len(CK.failed)))
        for m in CK.failed:
            print("  FAIL", m)
        return 1
    print("RESULT: ALL CHECKS PASSED (%d machine checks)" % CK.passed)
    print("CONCLUSION: VERIFIED CONDITIONAL (scoped): the second-high-base")
    print("            attempt yields no unconditional new exclusion; the")
    print("            obstruction is certified, and the exact conditional")
    print("            survivor sets for e3 in {0,2,>=4} are recorded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
