#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_certificate_31_268b.py -- DISCOVERY/packaging for the (31,268)
small-high-base candidate classification.

Writes certificate_31_268b.json: the exact candidate set S of small ordinary
high bases (<=10^8) outside A,C, its per-base legal exponent domains and paid
cost boundaries, the strict-exclusion counts, the exact survivors, and the
open-subdomain map.  verify31_268b.py is the independent acceptance verifier.
"""
import json
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "certificate_31_268b.json"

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


def derive_candidates():
    primes = sieve(K)
    primitive = [p for p in primes if p % 2 == 1 and p not in (7, 11, 19, 31)]
    sources_ok = 0
    extras = {}
    for x in primitive:
        if x % 3 != 2:
            continue
        if F(x) % 7 == 0 or F(x) % 19 == 0:
            continue
        sources_ok += 1
        big = sorted(q for q in factor(F(x)) if q > K)
        assert len(big) <= 1
        for r in big:
            if r == PIVOT:
                continue
            extras.setdefault(r, []).append(x)
    assert all(len(v) == 1 for v in extras.values())
    return primitive, extras, sources_ok


def prefix():
    phi = (31 ** 269 - 1) // 30
    assert phi % PIVOT == 0
    A = phi // PIVOT
    C = (PIVOT ** 103 - 1) // (PIVOT - 1)
    D = A * C
    X = 31 ** V_ROOT * PIVOT ** V_PIVOT
    assert gcd(X, D) == 1 and A % PIVOT != 0 and C % PIVOT != 0
    return A, C, D, X


def bmax_size(r):
    """Largest even b with r^b < 10^2400 (necessary from r^b | N < B)."""
    est = 2400 * 230259 // 100000 // max(1, len(str(r)) - 1)  # rough
    lo, hi = 2, 4
    while r ** hi < B:
        hi *= 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if r ** mid < B:
            lo = mid
        else:
            hi = mid - 1
    b = lo
    if b % 2:
        b -= 1
    assert r ** b < B <= r ** (b + 2)
    return b


def main():
    primitive, extras, sources_ok = derive_candidates()
    S = sorted(set(primitive) | set(extras))
    assert len(primitive) == 261 and len(extras) == 58 and len(S) == 319
    assert len(set(primitive) & set(extras)) == 0
    assert max(S) < 10 ** 8

    A, C, D, X = prefix()
    XD = X * D
    assert len(str(A)) == 397 and len(str(C)) == 358 and len(str(D)) == 755
    assert XD > 10 ** 1508
    assert all(is_prime(r) and r not in (7, 11, 19, 31, PIVOT) for r in S)
    assert all((A % r) and (C % r) for r in S)

    def LB(r, b):
        G = sigma(r, b)
        return D * (r ** b) * ((X * G) // gcd(X, G))

    caps = {}
    bmax = {}
    non3_legal = non3_surv = 0
    for r in S:
        if r == 3:
            continue
        bm = bmax_size(r)
        bmax[str(r)] = bm
        b = 4
        cap = 0
        while b <= bm:
            if LB(r, b) <= B:
                cap = b
                b += 2
            else:
                break
        assert cap and cap <= bm and LB(r, cap) <= B and LB(r, cap + 2) > B
        caps[str(r)] = cap
        non3_legal += (bm - 2) // 2
        non3_surv += (cap - 2) // 2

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
        dead = [b for b in legal if LB(3, b) > B]
        assert all(LB(3, b) > B for b in dead)
        base3[ctx] = {"legal": legal, "alive": alive, "dead": dead}
    pos = [b for b in base3["H3"]["alive"] if b <= H_MAX_POS_EULER]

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

    H4_surv = non3_surv + len(base3["H4"]["alive"])
    H3_surv = len(base3["H3"]["alive"])
    non3_excl = non3_legal - non3_surv
    cert = {
        "schema": "overnight31-268b/small-high-base/v1",
        "title": "Canonical (31,268), first fiber v_3229=102: exact small "
                 "high-base candidate classification and (base, exponent) "
                 "survivor map for the open H>=4 / H=3, 3 not | h+1 subdomains",
        "role": "claims bundle; verify31_268b.py is the independent "
                "acceptance verifier",
        "scope": {
            "key": [31, 268], "first_fiber": [3229, 102],
            "canonical_absences": [19, 7, 11],
            "excludes": "small ordinary high base p<=1e8 outside A,C and "
                        "(p, exponent) pairs whose paid cost exceeds 10^2400",
            "does_not_close": "key (31,268) or any shard; only a scoped "
                              "classification of the small witness",
        },
        "hypotheses": [
            {"id": "S1",
             "statement": "Frozen canonical (31,268) first fiber v_3229=102: "
                          "19,7,11 do not divide N, N < 10^2400, and the "
                          "anonymous blocks A = Phi_269(31)/3229, "
                          "C = Phi_103(3229) have no prime factor <= 10^8.",
             "source": "AstraFinalAfternoon2400/ThirtyOne + Audit receipts"},
            {"id": "S2",
             "statement": "Witness theorem (PR#15 SmallPivotRange.md): every "
                          "completion contains a non-Euler prime r in S with "
                          "r^4 | N, r != 31, 3229, and r outside A, C.",
             "source": "pr15branch Research/LiteratureBreakthrough2400/"
                       "SmallPivotRange.md, SmallHigh.md"},
            {"id": "S3",
             "statement": "Paid-cost lemma: with the fixed prefix X = "
                          "31^268 3229^102 and D = A C one has X*D | N; for a "
                          "further high base r^b || N (r outside X*D support) "
                          "the integer LB(r,b) = D * r^b * lcm(X, sigma(r^b)) "
                          "divides N, hence N >= LB(r,b).",
             "source": "total-inflow identity 2N = prod sigma(row); proof in "
                       "REPORT.md section 2"},
            {"id": "S4",
             "statement": "3-row length bans (unconditional): for h = v_3(N), "
                          "h+1 is not divisible by 5, 11, 23, 41, 53, 89, and "
                          "h <= 934 (PaidSquares gives h <= 212 when the Euler "
                          "prime is 1 mod 3 in the H=3 layer).",
             "source": "ThirdBaseThree.md section 4, PaidSquares.md"},
        ],
        "constants": {"root": ROOT, "v_root": V_ROOT, "pivot": PIVOT,
                      "v_pivot": V_PIVOT, "B": "10^2400", "K": K,
                      "canonical_bans": list(BANS),
                      "length_bans": list(LENGTH_BANS), "h_max": H_MAX,
                      "h_max_positive_euler": H_MAX_POS_EULER},
        "prefix": {"A_digits": len(str(A)), "C_digits": len(str(C)),
                   "D_digits": len(str(D)),
                   "XD_digits": len(str(XD)),
                   "XD_gt_1e1508": XD > 10 ** 1508},
        "candidate_set": {
            "primitive": primitive,
            "extras": {str(r): v for r, v in sorted(extras.items())},
            "sources_ok": sources_ok,
            "S": S,
            "counts": {"primitive": len(primitive), "extras": len(extras),
                       "S": len(S), "max_S": max(S),
                       "sources_ok": sources_ok},
            "filters": [
                "P = odd primes <= 1700 excluding the absent 7, 11, 19 and the "
                "fixed 31 (2 is not an ordinary prime base)",
                "extra r > 1700 enters S only if r is prime and r | F(x) for "
                "some x in P with x = 2 mod 3 and gcd(F(x), 7*19) = 1",
                "the fixed first pivot 3229 is excluded from S",
                "at most one prime factor > 1700 per F(x) because "
                "F(1700) < 1701^2",
                "S is an over-approximation: every filter above is a "
                "necessary condition, so enlarging would only weaken "
                "exclusions",
            ],
        },
        "caps": caps,
        "bmax_size": bmax,
        "base3": base3,
        "base3_positive_euler": pos,
        "totals": {
            "non3_legal_pairs": non3_legal,
            "non3_survivor_pairs": non3_surv,
            "non3_excluded_pairs": non3_excl,
            "H4_survivor_pairs": H4_surv,
            "H3_survivor_pairs": H3_surv,
            "base3_H4_legal": len(base3["H4"]["legal"]),
            "base3_H4_alive": len(base3["H4"]["alive"]),
            "base3_H4_dead": base3["H4"]["dead"],
            "base3_H3_legal": len(base3["H3"]["legal"]),
            "base3_H3_alive": len(base3["H3"]["alive"]),
            "H3_positive_euler_alive": len(pos),
            "H3_negative_class_alive": H3_surv - len(pos),
        },
        "groups": groups,
        "map": {
            "H>=4": "open on the %d survivor (r,b) pairs (r in S, r != 31, "
                    "3229; b even, 4 <= b <= cap_r, or r = 3 with b in the "
                    "H4 alive list); every other legal pair is excluded by "
                    "the strict paid-mass bound" % H4_surv,
            "H=3 and 3 not | h+1": "witness must be r = 3; open on the %d "
                                    "alive h values (even, 4..934, h+1 "
                                    "coprime to the five length bans, "
                                    "3 not | h+1); positive-Euler subcase "
                                    "(h <= 212) has %d alive values, "
                                    "negative-class subcase has %d"
                                    % (H3_surv, len(pos), H3_surv - len(pos)),
        },
    }
    OUT.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n",
                   encoding="utf8")
    print("|P|", len(primitive), "|extras|", len(extras), "|S|", len(S))
    print("non3: legal", non3_legal, "survivors", non3_surv,
          "excluded", non3_excl)
    print("base3 H4 legal/alive/dead", len(base3["H4"]["legal"]),
          len(base3["H4"]["alive"]), base3["H4"]["dead"])
    print("base3 H3 legal/alive", len(base3["H3"]["legal"]),
          len(base3["H3"]["alive"]), "positive <=212", len(pos))
    print("H4 survivors total", H4_surv, "H3 survivors", H3_surv)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
