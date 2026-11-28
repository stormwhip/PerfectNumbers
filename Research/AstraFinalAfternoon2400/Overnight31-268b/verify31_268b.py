#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify31_268b.py -- independent stdlib-only verifier for the (31,268)
small-high-base candidate classification.

Re-derives from scratch, with exact integer arithmetic:
  * the candidate set S of small ordinary high bases (small primes <=1700
    except the absent 7,11,19 and the fixed 31, plus the unique residual
    prime factor >1700 of F(x) = x^2+x+1 for x in P with x = 2 mod 3 and
    gcd(F(x),7*19)=1, excluding the fixed pivot 3229);
  * the fixed prefix A = Phi_269(31)/3229, C = Phi_103(3229), D = A*C,
    X = 31^268*3229^102 and X*D > 10^1508;
  * for every candidate r != 3 the paid-cost boundary
        LB(r,b) = D * r^b * lcm(X, sigma(r^b)),
    i.e. the largest even b with LB <= 10^2400 and the strict exclusion
    LB(r,b) > 10^2400 for every legal b beyond it;
  * the exact legal exponent domains for the base 3 in both contexts
    (H>=4: h even, 4..934, h+1 coprime to 5,11,23,41,53,89; H=3, 3 not|h+1:
    additionally 3 not|h+1), and the strict exclusions there;
  * exact survivor counts and the open-subdomain map.

Conditional inputs (listed in the certificate and REPORT.md): the frozen
canonical structure, the PR#15 witness theorem (S2), the paid-cost/total-inflow
lemma (S3), and the 3-row length bans plus PaidSquares h<=212 (S4).  No
probabilistic primality: all bases are <= F(1700) < 3e6 and are proved prime
by complete trial division.

Run:
    python -I -S -B -X int_max_str_digits=0 verify31_268b.py [--quiet]
Exit 0 means every machine check passed.
"""

import json
import sys
from hashlib import sha256
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
CERT_PATH = HERE / "certificate_31_268b.json"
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
    """Complete trial division; all our targets are < 3*10^6."""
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


def bmax_size(r):
    """Largest even b with r^b < 10^2400 (necessary because r^b | N < B)."""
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
    assert r ** b < B <= r ** (b + 2)
    return b


def legal3(b, h3):
    if b % 2 or b < 4 or b > H_MAX:
        return False
    if h3 and (b + 1) % 3 == 0:
        return False
    return all((b + 1) % q for q in LENGTH_BANS)


def main():
    cert = json.loads(CERT_PATH.read_bytes())

    CK.sec("0  certificate schema / scope / constants")
    CK.check(cert.get("schema") == "overnight31-268b/small-high-base/v1",
             "schema identifier")
    sc = cert["scope"]
    CK.check(sc["key"] == [ROOT, V_ROOT] and sc["first_fiber"] == [PIVOT, V_PIVOT],
             "canonical key (31,268), first fiber v_3229=102")
    CK.check(sc["canonical_absences"] == list(BANS), "canonical absences 19,7,11")
    co = cert["constants"]
    CK.check(co["K"] == K and co["B"] == "10^2400"
             and co["canonical_bans"] == list(BANS)
             and co["length_bans"] == list(LENGTH_BANS)
             and co["h_max"] == H_MAX
             and co["h_max_positive_euler"] == H_MAX_POS_EULER,
             "constants match the verifier's frozen values")
    hyp_ids = [h["id"] for h in cert["hypotheses"]]
    CK.check(hyp_ids == ["S1", "S2", "S3", "S4"],
             "four declared hypotheses S1-S4 (scope boundary)")
    for h in cert["hypotheses"]:
        print("  [INFO] %s: %s" % (h["id"], h["statement"].split(".")[0]))

    # ------------------------------------------------------------------
    CK.sec("1  fixed prefix A, C, D, X and X*D > 10^1508")
    phi = (ROOT ** 269 - 1) // (ROOT - 1)
    CK.check(phi % PIVOT == 0, "3229 divides Phi_269(31)")
    A = phi // PIVOT
    C = (PIVOT ** 103 - 1) // (PIVOT - 1)
    D = A * C
    X = ROOT ** V_ROOT * PIVOT ** V_PIVOT
    CK.check(A > 0 and C > 0 and D == A * C, "A,C,D positive and D = A*C")
    CK.check(gcd(X, D) == 1, "gcd(X,D)=1")
    CK.check(A % PIVOT != 0 and C % PIVOT != 0, "3229 is stripped from A and absent from C")
    CK.check(len(str(A)) == 397 and len(str(C)) == 358 and len(str(D)) == 755,
             "A has 397, C 358, D 755 decimal digits")
    CK.check(X * D > 10 ** 1508, "X*D > 10^1508 (exact integer comparison)")
    CK.check(cert["prefix"]["A_digits"] == 397
             and cert["prefix"]["C_digits"] == 358
             and cert["prefix"]["D_digits"] == 755
             and cert["prefix"]["XD_digits"] == len(str(X * D)),
             "certificate prefix digit claims match")

    # ------------------------------------------------------------------
    CK.sec("2  exact candidate set S (witness bases for the PR#15 filter)")
    primes = sieve(K)
    CK.check(len(primes) == 266, "pi(1700) = 266")
    primitive = [p for p in primes if p % 2 == 1 and p not in (7, 11, 19, 31)]
    CK.check(len(primitive) == 261, "|P| = 261 (odd primes <=1700 minus 7,11,19,31)")
    sources_ok = 0
    extras = {}
    for x in primitive:
        if x % 3 != 2:
            continue
        if F(x) % 7 == 0 or F(x) % 19 == 0:
            continue
        sources_ok += 1
        big = sorted(q for q in factorize(F(x)) if q > K)
        CK.check(len(big) <= 1, "at most one prime factor >1700 in F(%d)" % x)
        for r in big:
            if r == PIVOT:
                continue
            extras.setdefault(r, []).append(x)
    CK.check(all(len(v) == 1 for v in extras.values()),
             "each extra candidate has a unique divisibility source")
    S = sorted(set(primitive) | set(extras))
    CK.check(len(extras) == 58, "|extras| = 58 exactly (the doc's 162 is only an upper bound)")
    CK.check(len(S) == 319, "|S| = 319 exactly (the doc's 423 is only an upper bound)")
    CK.check(max(S) == 2507473 and max(S) < 10 ** 8,
             "max S = 2507473 < 10^8")
    CK.check(sources_ok == 81, "81 source primes x = 2 mod 3 with gcd(F(x),7*19)=1")
    cs = cert["candidate_set"]
    CK.check(cs["primitive"] == primitive, "primitive list matches")
    CK.check({int(k): v for k, v in cs["extras"].items()} == extras,
             "extras map (r -> unique source x) matches")
    CK.check(cs["S"] == S, "S list matches")
    CK.check(cs["sources_ok"] == sources_ok, "sources_ok matches")
    CK.check(cs["counts"] == {"primitive": 261, "extras": 58, "S": 319,
                              "max_S": 2507473, "sources_ok": 81},
             "candidate-set counts match")
    for r in S:
        CK.check(is_prime(r), "candidate %d is prime (complete trial division)" % r)
        CK.check(r not in (7, 11, 19, 31, PIVOT), "candidate %d not absent/fixed" % r)
        CK.check(A % r != 0 and C % r != 0,
                 "candidate %d is outside the anonymous blocks A,C" % r)
    # extra-prime verification against its source
    for r, xs in extras.items():
        x = xs[0]
        CK.check(x in primitive and x % 3 == 2, "source %d in P with x=2 mod 3" % x)
        CK.check(F(x) % r == 0 and r > K, "extra %d divides F(%d) and r>1700" % (r, x))

    # ------------------------------------------------------------------
    CK.sec("3  legal exponent domains and paid-cost boundaries (r != 3)")

    def LB(r, b):
        G = sigma(r, b)
        return D * (r ** b) * ((X * G) // gcd(X, G))

    caps = {}
    bmax = {}
    non3_legal = non3_surv = 0
    excluded_samples = 0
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
        CK.check(cap >= 4 and cap <= bm, "r=%d: paid-cost boundary inside legal domain" % r)
        CK.check(LB(r, cap) <= B, "r=%d: LB(cap=%d) <= 10^2400" % (r, cap))
        CK.check(LB(r, cap + 2) > B,
                 "r=%d: strict exclusion LB(cap+2=%d) > 10^2400" % (r, cap + 2))
        # monotonicity for the whole excluded tail (and the survivor domain)
        CK.check(r ** 2 * sigma(r, cap + 2) > sigma(r, cap),
                 "r=%d: LB(r,b) is strictly increasing in b" % r)
        caps[str(r)] = cap
        non3_legal += (bm - 2) // 2
        non3_surv += (cap - 2) // 2
        excluded_samples += (bm - cap) // 2
    CK.check({int(k): v for k, v in caps.items()}
             == {int(k): v for k, v in cert["caps"].items()},
             "certificate caps match the recomputed paid-cost boundaries")
    CK.check({int(k): v for k, v in bmax.items()}
             == {int(k): v for k, v in cert["bmax_size"].items()},
             "certificate bmax_size matches the recomputed legal size tails")
    CK.check(non3_legal == cert["totals"]["non3_legal_pairs"],
             "non-3 legal pair count matches")
    CK.check(non3_surv == cert["totals"]["non3_survivor_pairs"],
             "non-3 survivor pair count matches")
    CK.check(excluded_samples == cert["totals"]["non3_excluded_pairs"],
             "non-3 strict-excluded pair count matches")
    CK.check(non3_surv + excluded_samples == non3_legal,
             "survivors + excluded = legal (no pair lost)")
    print("  [INFO] %d non-3 candidate bases: legal %d pairs, survivor %d, "
          "strictly excluded %d" % (len(caps), non3_legal, non3_surv, excluded_samples))

    # ------------------------------------------------------------------
    CK.sec("4  base 3: legal domains in both open contexts")
    base3 = {}
    for ctx, h3 in (("H4", False), ("H3", True)):
        legal = [b for b in range(4, H_MAX + 1, 2) if legal3(b, h3)]
        alive = [b for b in legal if LB(3, b) <= B]
        dead = [b for b in legal if LB(3, b) > B]
        CK.check(all(LB(3, b) > B for b in dead),
                 "%s: every excluded 3-exponent has strict LB > 10^2400" % ctx)
        base3[ctx] = {"legal": legal, "alive": alive, "dead": dead}
    CK.check(base3 == {k: {kk: vv for kk, vv in v.items()}
                       for k, v in cert["base3"].items()},
             "base-3 legal/alive/dead lists match")
    CK.check(base3["H4"]["dead"] == [932],
             "H>=4 context: exactly h=932 is excluded by the strict bound")
    CK.check(base3["H3"]["dead"] == [],
             "H=3 context: no legal h is excluded by the paid-mass bound")
    pos = [b for b in base3["H3"]["alive"] if b <= H_MAX_POS_EULER]
    CK.check(pos == cert["base3_positive_euler"],
             "H=3 positive-Euler subcase (h<=212) list matches")
    CK.check(len(pos) == 45, "45 positive-Euler survivor h values")

    # ------------------------------------------------------------------
    CK.sec("5  totals, groups and the open-subdomain map")
    tt = cert["totals"]
    H4 = non3_surv + len(base3["H4"]["alive"])
    H3 = len(base3["H3"]["alive"])
    CK.check(H4 == tt["H4_survivor_pairs"] == 24492,
             "H>=4 survivor pairs = 24492")
    CK.check(H3 == tt["H3_survivor_pairs"] == 205,
             "H=3 survivor h values = 205")
    CK.check(len(pos) == tt["H3_positive_euler_alive"]
             and H3 - len(pos) == tt["H3_negative_class_alive"],
             "H=3 Euler-class split counts match")
    CK.check(tt["non3_excluded_pairs"] == 108609
             and tt["non3_legal_pairs"] == 132796,
             "exact non-3 legal/excluded totals")
    CK.check(len(base3["H3"]["legal"]) == 205
             and len(base3["H4"]["legal"]) == 306,
             "base-3 legal domain counts 306 (H4) / 205 (H3)")
    # magnitude groups
    groups = {}
    for r in S:
        if r == 3:
            key = "3"
        elif r < 10:
            key = "5-9"
        elif r < 100:
            key = "10-99"
        elif r <= 1700:
            key = "100-1700"
        elif r < 10 ** 4:
            key = "1701-9999"
        elif r < 10 ** 5:
            key = "1e4-1e5"
        else:
            key = "1e5-2.6e6"
        groups[key] = groups.get(key, 0) + 1
    CK.check(groups == cert["groups"],
             "candidate magnitude groups match")
    mp = cert["map"]
    CK.check(str(H4) in mp["H>=4"] and str(H3) in mp["H=3 and 3 not | h+1"],
             "open-subdomain map quotes the recomputed survivor counts")
    print("  [INFO] open map: H>=4 on %d (r,b) survivor pairs; "
          "H=3 with 3 not|h+1 on %d h values (%d positive-Euler, %d negative-class)"
          % (H4, H3, len(pos), H3 - len(pos)))

    print("\n" + "=" * 72)
    if CK.failed:
        print("RESULT: FAIL (%d checks passed, %d failed)"
              % (CK.passed, len(CK.failed)))
        for m in CK.failed:
            print("  FAIL", m)
        return 1
    print("RESULT: ALL CHECKS PASSED (%d machine checks)" % CK.passed)
    print("CONCLUSION: VERIFIED CONDITIONAL (scoped).  Exact candidate set "
          "|S|=%d;" % len(S))
    print("            exact strict exclusions and survivor map for the open")
    print("            H>=4 and H=3, 3 not|h+1 subdomains of first fiber 102.")
    print("            Key (31,268) and all shards remain OPEN.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
