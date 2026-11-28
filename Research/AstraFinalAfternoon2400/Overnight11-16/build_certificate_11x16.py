#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DISCOVERY/packaging for the (11,16) task.

Recovers the exact first-pivot domain (47 live first exponents, raw strict
tail 143), the 25 prior accepted fibers, the 4 nested fibers of Nested.md
(10,13,25,26), and the exact residual list.  Also assembles, for the
residual exponents, the frozen-evidence factor status used for the honest
obstruction analysis.

Uses the frozen repository data only:
  * ElevenThirteen/Forests.json.gz           (25 accepted first-fiber forests)
  * ElevenThirteen/ForestCoverage.json       (accepted/remaining lists)
  * ElevenThirteen/Second-11-16-{10,13,25,26}.json.gz
  * Research/NightOrder/ECPP/*.json.gz       (frozen ECPP corpus, 17801 chains)

Exploratory; the acceptance verifier verify11x16.py is separate and re-derives
all claims from frozen inputs.
"""
import gzip
import json
import struct
import sys
from hashlib import sha256
from math import gcd, prod
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "certificate_11x16.json"

P, E = 11, 16
T = 50544702849929377
B = 10 ** 2400
BANS = (19, 7)

# frozen input hashes (from the frozen receipts)
FORESTS_SHA = "141fa902e99953ad720e34360ed7e456a83c90133be31b092fcbfec4029f978f"
SECOND_SHA = {
    10: "77618e12e17c01c99fb4b8f899641dee2763b4c9baef9aa1011230bd7c8f3f04",
    13: "a7b772587e78e66d57060cb99f25b52ab052e84ded7a64987f31eb677b0a0b10",
    25: "76d740a16a12f33694491bc7d043cee8e4de829372fbf5242fb2b55183c9ad9a",
    26: "49d9f7a2ed23a932c6306e5cfb1fd2321c6906b19bfe70d9e0c91846ff2cdef1",
}
# T-1 = 2^5 * 3 * 11 * 17 * 61 * 7321 * 6304673  (Pratt/Pocklington data;
# per-prime witness a, checked by exact modular exponentiation)
T_MINUS_1 = [(2, 5, 5), (3, 1, 2), (11, 1, 2), (17, 1, 2), (61, 1, 2),
             (7321, 1, 2), (6304673, 1, 2)]

ACCEPTED = [9, 14, 20, 21, 32, 33, 34, 37, 38, 44, 45, 48, 49, 50, 54, 56,
            57, 58, 61, 62, 64, 66, 68, 69, 70]
RESIDUAL22 = [1, 2, 4, 6, 8, 10, 12, 13, 16, 18, 22, 24, 25, 26, 28, 30, 36,
              40, 42, 46, 52, 60]
NESTED = [10, 13, 25, 26]
OPEN18 = [1, 2, 4, 6, 8, 12, 16, 18, 22, 24, 28, 30, 36, 40, 42, 46, 52, 60]
# CORRECTION (v2): 52 and 60 are NOT closed.  The earlier fixed-Euler
# weight-two price is retracted; the external-Euler i-branch is recorded in
# `price_ibranch` below and only excludes subcases.
PRICE_CLOSED_OLD = [52, 60]
EXPECTED_NESTED = {10: {"forests": 4, "splits": 1, "prices": 0},
                   13: {"forests": 4, "splits": 1, "prices": 0},
                   25: {"forests": 56, "splits": 3, "prices": 1},
                   26: {"forests": 57, "splits": 2, "prices": 0}}


def is_prime64(n):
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


def small_primes(limit):
    bs = bytearray(b"\x01") * (limit + 1)
    bs[0] = bs[1] = 0
    i = 2
    while i * i <= limit:
        if bs[i]:
            bs[i * i::i] = bytearray(len(bs[i * i::i]))
        i += 1
    return [i for i in range(3, limit + 1) if bs[i]]


def ecpp_subjects():
    """All first-level (subject) primes of the frozen ECPP corpus."""
    subs = set()
    for p in (REPO / "Research/NightOrder/ECPP").iterdir():
        try:
            rows = json.loads(gzip.decompress(p.read_bytes()))
        except Exception:
            continue
        for row in rows:
            subs.add(int(row[0]))
    return subs


def main():
    fc = json.loads((REPO / "Research/AstraFinalAfternoon2400/ElevenThirteen/"
                     "ForestCoverage.json").read_bytes())["11:16"]
    assert fc["accepted"] == ACCEPTED and fc["remaining"] == RESIDUAL22
    assert fc["pivot"] == T

    # exact domain (local reimplementation of the frozen Coverage.domain rule)
    def geometric(p, e):
        return (p ** (e + 1) - 1) // (p - 1)

    def vp(n, p):
        k = 0
        while n % p == 0:
            n //= p
            k += 1
        return k

    def trim(n, p):
        while n % p == 0:
            n //= p
        return n

    def legal(rows):
        names = dict(rows)
        if len(names) != len(rows) or any(q in BANS for q in names):
            return False
        if sum(f % 2 for f in names.values()) > 1:
            return False
        if any(f % 2 and (f % 4 != 1 or q % 4 != 1) for q, f in names.items()):
            return False
        x = prod(q ** f for q, f in names.items())
        s = prod(geometric(q, f) for q, f in names.items())
        if gcd(s, prod(BANS)) != 1 or s > 2 * x:
            return False
        sd = s >> vp(s, 2)
        d = sd
        for q, f in names.items():
            if sd % (q ** (f + 1)) == 0:
                return False
            d = trim(d, q)
        return x * d <= B

    a0 = geometric(P, E)
    assert a0 == T
    c = vp(a0, T)
    x = P ** E
    live, rejected = [], []
    raw = c
    r = x * T ** c
    while r <= B:
        (live if legal(((P, E), (T, raw))) else rejected).append(raw)
        raw += 1
        r *= T
    assert len(live) == 47 and raw == 143, (len(live), raw)
    assert live == sorted(ACCEPTED + RESIDUAL22)

    # frozen factor corpus for obstruction: ECPP subjects + trial division 1e6
    subs = ecpp_subjects()
    sp = small_primes(10 ** 6)

    def strip(n, U):
        g = gcd(n, U)
        while g != 1:
            n //= g
            g = gcd(n, U)
        return n

    def frozen_prime(q):
        from hashlib import sha256 as _s
        p = (REPO / "Research/NightOrder/ECPP" /
             (_s(str(q).encode()).hexdigest()[:24] + ".json.gz"))
        if not p.is_file():
            return False
        rr = json.loads(gzip.decompress(p.read_bytes()))
        return bool(rr) and rr[0][0] == q

    obstruction = {}
    for f in OPEN18:
        S = geometric(P, E) * (geometric(T, f) // (2 if f % 2 else 1))
        D = strip(S, P * T)
        known = []
        for q in sp:
            if D % q == 0 and is_prime64(q):
                known.append(q)
        for q in subs:
            if q > 10 ** 6 and D % q == 0:
                known.append(q)
        known = sorted(set(known))
        rem = D
        for q in known:
            while rem % q == 0:
                rem //= q
        if rem > 1 and (is_prime64(rem) or frozen_prime(rem)):
            known.append(rem)
            known = sorted(set(known))
            rem = 1
        x = P ** E * T ** f
        obstruction[str(f)] = {
            "D_digits": len(str(D)),
            "known_prime_factors": [str(q) for q in known],
            "known_factor_digit_lengths": sorted((len(str(q)) for q in known),
                                                 reverse=True),
            "unfactored_cofactor_digits": len(str(rem)),
            "cofactor_is_one": rem == 1,
            "forced_first_fiber_mass_digits": len(str(x * D)),
            "full_level1_bound_digits_if_D_split": len(str(x * D * D)),
        }
        print("f", f, "D", len(str(D)), "known", len(known),
              "cofactor", len(str(rem)), flush=True)

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import price_11x16 as PRICE

    def floor_log10(num, den):
        return len(str(num // den)) - 1

    # ---------------------------------------------------------------
    # CORRECTED external-Euler i-branch (v2).
    # For f even the Euler prime is external, so i = v_t(q+1) can be > 0.
    # t-supply identity: f = 1 + e + sum_atoms b, with e = v_t(sigma(q^alpha)).
    # alpha <= 3433 (5^3434 > 10^2400) forces v_t((alpha+1)/2) = 0, hence
    # e = i exactly.  So sum_atoms b = f - 1 - i = d - i (requires i <= d).
    # Atom price (weight two, as in the audited (11,48) enumeration): every
    # ordinary atom costs >= t^(2b)/F, so the atom base values multiply to at
    # least t^(2(d-i))/F.  Euler mass: q >= Q(i) = max(5, 2 t^i - 1), and for
    # alpha >= 5, q^alpha >= Q(i)^5.
    #   alpha = 1 :  N >= 11^16 t^f Q(i)   t^(2(d-i)) / F
    #   alpha >= 5:  N >= 11^16 t^f Q(i)^5 t^(2(d-i)) / F
    # The i=0 fixed-Euler-style inequality is only the i=0 slice of alpha=1.
    ibranch = {}
    for f in PRICE_CLOSED_OLD:
        d = f - 1
        F, losses = PRICE.price(d)
        num_base = P ** E * T ** f * F.denominator
        floors1, closed1 = {}, []
        for i in range(0, d + 1):
            Q = max(5, 2 * T ** i - 1)
            num = num_base * Q * T ** (2 * (d - i))
            floors1[str(i)] = floor_log10(num, F.numerator)
            if num > B * F.numerator:
                closed1.append(i)
        closed5 = []
        for i in range(0, d + 1):
            Q = max(5, 2 * T ** i - 1)
            num = num_base * Q ** 5 * T ** (2 * (d - i))
            if num > B * F.numerator:
                closed5.append(i)
        imax1 = max(closed1)
        assert closed1 == list(range(0, imax1 + 1))
        assert closed5 == list(range(0, d + 1)), (f, closed5)
        ibranch[str(f)] = {
            "d": d,
            "F": [str(F.numerator), str(F.denominator)],
            "loss_candidates": sorted(str(r) for r in losses),
            "i_domain": "0 <= i <= d; i > d contradicts the t-supply identity",
            "Q_formula": "max(5, 2*t^i - 1)  (q = 1 mod 4 and q = -1 mod t^i)",
            "alpha_split": "Euler exponent alpha = 1 mod 4, so alpha = 1 or "
                           "alpha >= 5; alpha <= 3433 because 5^3434 > 10^2400",
            "e_equals_i": "e = v_t(sigma(q^alpha)) = i because "
                          "(alpha+1)/2 <= 1717 < t",
            "bound_alpha1": "N >= 11^16 * t^f * Q(i) * t^(2(d-i)) / F",
            "bound_alpha_ge5": "N >= 11^16 * t^f * Q(i)^5 * t^(2(d-i)) / F",
            "alpha1_closed_i": closed1,
            "alpha1_open_i": list(range(imax1 + 1, d + 1)),
            "alpha1_floors": floors1,
            "alpha_ge5_closed_i": closed5,
            "alpha_ge5_open_i": [],
            "verdict": "only alpha=1 with i in [%d,%d] remains open at f=%d"
                       % (imax1 + 1, d, f),
        }
        print("i-branch f", f, "d", d, "F", F, "alpha1 closed i<=", imax1,
              "open i", imax1 + 1, "..", d, "alpha>=5 closed all", flush=True)

    cert = {
        "schema": "overnight11-16/partial-first-fiber/v2",
        "title": "Canonical (11,16): independent replay of 25 accepted + 4 "
                 "nested first fibers; corrected external-Euler i-branch for "
                 "the weight-two t-price; exact residual 18",
        "role": "claims bundle; verify11x16.py is the independent acceptance "
                "entry point",
        "scope": {
            "root": P, "exponent": E, "value_bound": "N < 10^2400",
            "canonical_absences": [19, 7],
            "forced_first_pivot": str(T),
            "first_pivot_relation": "sigma(11^16) = 50544702849929377 = t",
            "closed_here": "25 prior forests (from Forests.json.gz) + 4 nested "
                           "packets (10,13,25,26) independently replayed",
            "not_closed": "the residual 18 first exponents (see residual_18). "
                          "The earlier claim that 52 and 60 are closed is "
                          "RETRACTED (fixed-Euler price applied to an external "
                          "Euler prime); only alpha>=5 and alpha=1 with small "
                          "i are excluded there (see price_ibranch).",
            "key_status": "key (11,16) / shard P11_I00005 NOT closed",
            "covered_first_fibers": 29,
            "residual_count": 18,
        },
        "frozen_inputs": {
            "ElevenThirteen/Forests.json.gz": FORESTS_SHA,
            "ElevenThirteen/Second-11-16-10.json.gz": SECOND_SHA[10],
            "ElevenThirteen/Second-11-16-13.json.gz": SECOND_SHA[13],
            "ElevenThirteen/Second-11-16-25.json.gz": SECOND_SHA[25],
            "ElevenThirteen/Second-11-16-26.json.gz": SECOND_SHA[26],
        },
        "t_pratt": {"T": str(T), "T_minus_1_factors": T_MINUS_1},
        "domain": {
            "live_count": 47, "raw_strict_tail": raw,
            "live": live, "rejected_count": len(rejected),
        },
        "accepted_25": ACCEPTED,
        "nested_covered": NESTED,
        "residual_22": RESIDUAL22,
        "residual_18": OPEN18,
        "price_closed": [],
        "price_retraction": {
            "retracted_claim": "52 and 60 were claimed closed by the "
                               "weight-two t-price in the fixed-Euler form",
            "audit_finding": "for even f the Euler prime is external, so "
                             "i = v_t(q+1) can be nonzero; the correct bound "
                             "is 11^16 t^f Q(i) t^(2(d-i))/F with "
                             "Q(i)=max(5,2t^i-1), which only closes i <= 11 "
                             "(f=52) and i <= 35 (f=60) in the alpha=1 branch",
            "status": "RETRACTED; f=52 and f=60 are NOT closed",
            "old_claim_data": {},
        },
        "price_ibranch": ibranch,
        "residual_16_retracted": [f for f in OPEN18 if f not in PRICE_CLOSED_OLD],
        "nested_expected": {str(k): dict(v) for k, v in EXPECTED_NESTED.items()},
        "obstruction": obstruction,
        "recovered_from": "ElevenThirteen/ForestCoverage.json + Nested.md "
                          "(exact lists) and Forests.json.gz / Second packets",
    }
    cert["price_retraction"]["old_claim_data"] = {
        "price_closed": PRICE_CLOSED_OLD,
        "note": "the old fixed-Euler-only floors were 2588 (f=52) and 2989 "
                "(f=60); they correspond to i=0 and are not a proof of closure",
    }
    OUT.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n",
                   encoding="utf8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
