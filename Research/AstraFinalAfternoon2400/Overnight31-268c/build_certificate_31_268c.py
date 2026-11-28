#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_certificate_31_268c.py -- DISCOVERY/packaging for the second-high-base
attempt on the (31,268) first-fiber survivors.

Produces certificate_31_268c.json:
  * the inherited survivor structure (re-derived: candidate set S, paid-cost
    boundaries, H>=4 and H=3 survivor sets);
  * the rigorous obstruction for adding an *unconditional* second-high-base
    charge (what is shared vs charged twice);
  * the exact conditional refinements when the 3-status is fixed:
        subcase A: e3 >= 4  => 81 | N,
        subcase B: e3 = 2   => 117 | N,
        subcase C: e3 = 0   => no fixed extra factor;
  * exact new survivor sets in each subcase.

verify31_268c.py is the independent acceptance verifier.
"""
import json
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "certificate_31_268c.json"
PREV = HERE.parent / "Overnight31-268b" / "certificate_31_268b.json"

ROOT, V_ROOT = 31, 268
PIVOT, V_PIVOT = 3229, 102
B = 10 ** 2400
BANS = (19, 7, 11)
K = 1700
LENGTH_BANS = (5, 11, 23, 41, 53, 89)
H_MAX = 934
H_MAX_POS_EULER = 212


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


def factor(n):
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
    # ---------------------------------------------------------------- prefix
    phi = (ROOT ** 269 - 1) // (ROOT - 1)
    assert phi % PIVOT == 0
    A = phi // PIVOT
    C = (PIVOT ** 103 - 1) // (PIVOT - 1)
    D = A * C
    X = ROOT ** V_ROOT * PIVOT ** V_PIVOT
    assert gcd(X, D) == 1 and X * D > 10 ** 1508

    def LB(r, b):
        G = sigma(r, b)
        return D * (r ** b) * ((X * G) // gcd(X, G))

    # ---------------------------------------------------------- candidate S
    primes = sieve(K)
    primitive = [p for p in primes if p % 2 == 1 and p not in (7, 11, 19, 31)]
    extras = {}
    for x in primitive:
        if x % 3 != 2 or F(x) % 7 == 0 or F(x) % 19 == 0:
            continue
        big = sorted(q for q in factor(F(x)) if q > K)
        assert len(big) <= 1
        for r in big:
            if r != PIVOT:
                extras.setdefault(r, []).append(x)
    S = sorted(set(primitive) | set(extras))
    assert len(primitive) == 261 and len(extras) == 58 and len(S) == 319

    # ------------------------------------------------- base survivor domain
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
        assert r ** b < B <= r ** (b + 2)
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
        assert cap >= 4 and cap <= bm and LB(r, cap) <= B and LB(r, cap + 2) > B
        caps[str(r)] = cap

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

    non3_surv = sum((caps[str(r)] - 2) // 2 for r in S if r != 3)
    H4_surv = non3_surv + len(base3["H4"]["alive"])
    H3_surv = len(base3["H3"]["alive"])
    assert non3_surv == 24187 and H4_surv == 24492 and H3_surv == 205

    # ------------------------------------- obstruction: subsumed sigma rows
    # sigma-product rows sigma(31^268)sigma(r^b), sigma(3229^102)sigma(r^b),
    # and base-value/lcm rows are all already divisors of LB(r,b).
    subsumption_ok = True
    subsumption_count = 0
    for r in S:
        if r == 3:
            vals = [(3, b) for b in base3["H4"]["alive"]]
        else:
            vals = [(r, b) for b in range(4, caps[str(r)] + 1, 2)]
        for r0, b in vals:
            G = sigma(r0, b)
            L = LB(r0, b)
            if L % (PIVOT * A * G) or L % (C * G):
                subsumption_ok = False
            subsumption_count += 1
    assert subsumption_ok and subsumption_count == 24492

    # ------------------------------- conditional subcases on v_3(N) = e3
    subcase = {}
    for tag, extra in (("A", 81), ("B", 117)):
        capsN = {}
        removed = []
        for r in S:
            if r == 3:
                continue
            b = caps[str(r)]
            while b >= 4 and lcm(LB(r, b), extra) > B:
                b -= 2
            assert b >= 4 and lcm(LB(r, b), extra) <= B
            if b != caps[str(r)]:
                removed.append([r, caps[str(r)], b])
            capsN[str(r)] = b
        surv = sum((b - 2) // 2 for b in capsN.values())
        subcase[tag] = {"extra": extra, "caps": capsN,
                        "removed": removed, "non3_survivors": surv}
    # subcase A: base 3 row already carries 81
    assert all(lcm(LB(3, b), 81) == LB(3, b) for b in base3["H4"]["alive"])
    # subcase B: witness r = 3 impossible (e3 = 2 < 4)
    A_surv = subcase["A"]["non3_survivors"] + len(base3["H4"]["alive"])
    B_surv = subcase["B"]["non3_survivors"]
    assert subcase["A"]["non3_survivors"] == 24141
    assert subcase["B"]["non3_survivors"] == 24136
    assert len(subcase["A"]["removed"]) == 46
    assert len(subcase["B"]["removed"]) == 51

    prev = json.loads(PREV.read_bytes())
    cert = {
        "schema": "overnight31-268c/second-high-base/v1",
        "title": "Canonical (31,268), first fiber v_3229=102: obstruction for a "
                 "second high ordinary base and exact conditional refinements "
                 "by the v_3(N) subcase",
        "role": "claims bundle; verify31_268c.py is the independent "
                "acceptance verifier",
        "scope": {
            "key": [31, 268], "first_fiber": [3229, 102],
            "canonical_absences": [19, 7, 11],
            "result": "no unconditional new survivor exclusion; rigorous "
                      "obstruction for the second-high-base charge; exact "
                      "conditional refinements for e3>=4 and e3=2; H=3 "
                      "unchanged",
            "does_not_close": "key (31,268), any shard, or any subdomain",
        },
        "frozen_reference": {
            "Overnight31-268b/certificate_31_268b.json": __import__("hashlib")
            .sha256(PREV.read_bytes()).hexdigest(),
        },
        "constants": {"root": ROOT, "v_root": V_ROOT, "pivot": PIVOT,
                      "v_pivot": V_PIVOT, "B": "10^2400", "K": K,
                      "canonical_bans": list(BANS),
                      "length_bans": list(LENGTH_BANS), "h_max": H_MAX,
                      "h_max_positive_euler": H_MAX_POS_EULER},
        "hypotheses": [
            {"id": "S1",
             "statement": "frozen canonical (31,268), first fiber v_3229=102, "
                          "19,7,11 not dividing N, N < 10^2400, A,C roughness",
             "source": "frozen project input"},
            {"id": "S2",
             "statement": "PR#15 witness theorem: a non-Euler high base "
                          "r in S, r^4|N, r != 31,3229, outside A,C",
             "source": "SmallPivotRange.md / SmallHigh.md"},
            {"id": "S3",
             "statement": "paid-cost lemma: X*D | N and for a high row r^b, "
                          "LB(r,b) = D*r^b*lcm(X,sigma(r^b)) | N",
             "source": "total-inflow identity, previous certificate"},
            {"id": "S4",
             "statement": "3-row length bans and PaidSquares h<=212 for the "
                          "H=3 positive-Euler class",
             "source": "ThirdBaseThree.md / PaidSquares.md"},
            {"id": "O1",
             "statement": "safe two-row divisor: for a second high ordinary "
                          "row z^(b'), being the base value and the odd sigma "
                          "output of another row, one has "
                          "X*D*lcm(r^b*sigma(r^b), z^(b')*sigma(z^(b'))) | N; "
                          "hence N >= D*lcm(X, r^b*sigma(r^b), second-row mass)",
             "source": "proof in REPORT.md section 1"},
            {"id": "O2",
             "statement": "obstruction: no fixed integer >1 divides the second "
                          "row's base value z^(b') for all admissible primes z "
                          "(z can be any prime outside the fixed/banned set), "
                          "and the non-shared part of sigma(z^(b')) has no "
                          "certified lower bound; the sigma-product rows "
                          "sigma(31)*sigma(r), sigma(3229)*sigma(r) are "
                          "already divisors of LB(r,b). Hence the second-row "
                          "lcm increment is not bounded below by >1 and no "
                          "unconditional improvement follows.",
             "source": "proof in REPORT.md section 1"},
        ],
        "base_survivors": {
            "primitive": primitive, "extras": {str(r): v for r, v in
                                               sorted(extras.items())},
            "S": S, "caps": caps, "bmax_size": bmax,
            "base3": {k: v for k, v in base3.items()},
            "base3_positive_euler": [b for b in base3["H3"]["alive"]
                                     if b <= H_MAX_POS_EULER],
            "non3_survivor_pairs": non3_surv,
            "H4_survivor_pairs": H4_surv,
            "H3_survivor_pairs": H3_surv,
        },
        "obstruction": {
            "subsumption_checked_pairs": subsumption_count,
            "subsumption_ok": subsumption_ok,
            "second_row_mass_no_universal_divisor": True,
            "second_row_sigma_nonshared_no_bound": True,
            "verdict": "second high ordinary base gives no unconditional extra "
                       "exclusion; stop as instructed",
        },
        "conditional_subcases": {
            "A": {"condition": "e3 = v_3(N) >= 4", "extra_fixed_divisor": 81,
                  "reason": "3^e3 | N and e3 >= 4, so 81 | N; lcm(LB1,81) | N",
                  "caps": subcase["A"]["caps"],
                  "removed": subcase["A"]["removed"],
                  "non3_survivors": subcase["A"]["non3_survivors"],
                  "H4_total": A_surv},
            "B": {"condition": "e3 = 2", "extra_fixed_divisor": 117,
                  "reason": "3^2 || N and 13 = sigma(9) | N, so 117 | N",
                  "caps": subcase["B"]["caps"],
                  "removed": subcase["B"]["removed"],
                  "non3_survivors": subcase["B"]["non3_survivors"],
                  "H4_total": B_surv},
            "C": {"condition": "e3 = 0 (3 not dividing N)",
                  "extra_fixed_divisor": 1,
                  "reason": "no fixed extra divisor from the 3 row",
                  "H4_total": H4_surv},
        },
        "H3_subdomain": {
            "survivors": H3_surv,
            "note": "H=3 has exactly the three high bases 3,31,3229, so no "
                    "second high ordinary base exists; LB(3,b) already "
                    "contains 3^b (b>=4), so 81 gives no gain; unchanged",
        },
        "totals": {
            "unconditional_H4_survivor_pairs": H4_surv,
            "conditional_A_H4_survivor_pairs": A_surv,
            "conditional_B_H4_survivor_pairs": B_surv,
            "conditional_C_H4_survivor_pairs": H4_surv,
            "H3_survivor_h_values": H3_surv,
            "new_unconditional_exclusions": 0,
            "new_conditional_exclusions_A": 46,
            "new_conditional_exclusions_B": 51,
        },
    }
    OUT.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n",
                   encoding="utf8")
    print("base survivors: non3", non3_surv, "H4", H4_surv, "H3", H3_surv)
    print("obstruction checks:", subsumption_count, "pairs, ok", subsumption_ok)
    print("subcase A: extra 81, removed", len(subcase["A"]["removed"]),
          "non3", subcase["A"]["non3_survivors"], "H4 total", A_surv)
    print("subcase B: extra 117, removed", len(subcase["B"]["removed"]),
          "non3", subcase["B"]["non3_survivors"], "H4 total", B_surv)
    print("subcase C: unchanged H4", H4_surv, "; H3", H3_surv)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
