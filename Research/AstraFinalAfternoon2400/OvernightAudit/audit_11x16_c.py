#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit (part C) of Overnight11-16: the frozen-evidence
obstruction table for the 16 residual first fibers (REPORT.md section 4 /
certificate["obstruction"]), plus a few report-claim cross-checks.

Run:
    python -I -S -B -X int_max_str_digits=0 audit_11x16_c.py
"""

import gzip
import json
import runpy
import sys
from hashlib import sha256
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASTRA = HERE.parent
CERT = ASTRA / "Overnight11-16" / "certificate_11x16.json"
B = 10 ** 2400
P, E, T = 11, 16, 50544702849929377
REPO = HERE.parents[2]
ECPP = REPO / "Research" / "NightOrder" / "ECPP"

# my own part-B primitives (is_prime64, certify_ecpp, ecpp_level, ...)
Bmod = runpy.run_path(str(HERE / "audit_11x16_b.py"))
is_prime64 = Bmod["is_prime64"]
certify_ecpp = Bmod["certify_ecpp"]
St = Bmod["St"]
floor10 = Bmod["floor10"]


class Audit:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def sec(self, t):
        print("\n== %s ==" % t)

    def check(self, cond, msg, detail=""):
        if cond:
            self.passed += 1
            print("  [PASS] %s" % msg)
        else:
            self.failed.append((msg, detail))
            print("  [FAIL] %s   %s" % (msg, detail))


A = Audit()


def frozen_ecpp_prime(q):
    h = sha256(str(q).encode()).hexdigest()[:24]
    p = ECPP / (h + ".json.gz")
    if not p.is_file():
        return False
    rows = json.loads(gzip.decompress(p.read_bytes()))
    if not rows or rows[0][0] != q:
        return False
    return certify_ecpp(q, rows)


def sieve(limit):
    bs = bytearray(b"\x01") * (limit + 1)
    bs[0] = bs[1] = 0
    i = 2
    while i * i <= limit:
        if bs[i]:
            bs[i * i::i] = b"\x00" * (((limit - i * i) // i) + 1)
        i += 1
    return [i for i in range(limit + 1) if bs[i]]


def main():
    cert = json.loads(CERT.read_bytes())
    ob = cert["obstruction"]
    residual = cert["residual_16"]
    PRIMES1E6 = sieve(10 ** 6)
    A.sec("0  trial-division completeness of the 'known factors' lists")
    for f in residual:
        info = ob[str(f)]
        s = St([(P, E), (T, f)])
        rem = s.D
        for qs in info["known_prime_factors"]:
            q = int(qs)
            while rem % q == 0:
                rem //= q
        small = [p for p in PRIMES1E6 if rem % p == 0]
        A.check(not small,
                "f=%d: unfactored cofactor has no prime factor <= 10^6 "
                "(lists complete vs trial division)" % f)

    A.sec("1  forced first-fiber mass and D for the residual 16")
    maxmass = None
    for f in residual:
        info = ob[str(f)]
        s = St([(P, E), (T, f)])
        D = s.D
        base = 11 ** 16 * T ** f * D
        A.check(len(str(D)) == info["D_digits"],
                "f=%d: D digit count %d matches certificate" % (f, len(str(D))))
        A.check(len(str(base)) == info["forced_first_fiber_mass_digits"],
                "f=%d: forced mass X*D digit count %d matches certificate"
                % (f, len(str(base))))
        A.check(base < B, "f=%d: forced first-fiber mass X*D < 10^2400" % f)
        A.check(len(str(base * D)) == info["full_level1_bound_digits_if_D_split"],
                "f=%d: full level-1 split bound X*D^2 digit count matches" % f)
        maxmass = len(str(base)) if maxmass is None else max(maxmass, len(str(base)))
        # known prime factors of D from the frozen evidence
        rem = D
        for qs in info["known_prime_factors"]:
            q = int(qs)
            A.check(D % q == 0, "f=%d: listed factor %s divides D" % (f, qs))
            if q < 2 ** 64:
                A.check(is_prime64(q), "f=%d: listed factor %s prime (64-bit)" % (f, qs))
            else:
                A.check(frozen_ecpp_prime(q),
                        "f=%d: listed large factor %s has a frozen ECPP proof"
                        % (f, qs[:20] + "..."))
            while rem % q == 0:
                rem //= q
            A.check(len(str(q)) in info["known_factor_digit_lengths"],
                    "f=%d: factor digit length recorded" % f)
        A.check(len(str(rem)) == info["unfactored_cofactor_digits"],
                "f=%d: unfactored cofactor digit count %d matches"
                % (f, len(str(rem))))
        A.check(info["cofactor_is_one"] == (rem == 1),
                "f=%d: complete-factorisation flag matches" % f)
        if rem > 1:
            if rem < 2 ** 64:
                A.check(not is_prime64(rem),
                        "f=%d: unfactored cofactor is not a known small prime" % f)
            else:
                A.check(not frozen_ecpp_prime(rem),
                        "f=%d: unfactored cofactor is not a frozen certified prime" % f)
    A.check(maxmass == 1554, "max forced mass digits over residual = 1554 (f=46)")
    A.check(len(str(ob["46"]["D_digits"])) > 0 and ob["46"]["D_digits"] == 769,
            "f=46: D has 769 digits (largest residual)")

    A.sec("2  report cross-checks")
    A.check(sorted(ob) == sorted(str(f) for f in residual) or
            sorted(int(k) for k in ob) == sorted(residual),
            "obstruction table covers exactly the residual 16")
    # f=52 and f=60 level-1 split sizes quoted in REPORT section 4
    for f, digits in ((52, 2623), (60, 3024)):
        s = St([(P, E), (T, f)])
        bound = 11 ** 16 * T ** f * s.D * s.D
        A.check(len(str(bound)) == digits,
                "f=%d: level-1 split size X*D^2 has %d digits" % (f, digits))
        A.check(bound > B,
                "f=%d: a complete level-1 split would suffice by size" % f)
        print("  [INFO] f=%d: D has %d digits; REPORT's 'unfactored cofactor "
              "859/998 digits' is prose discovery data not present in the "
              "certificates, so it is not machine-checked here."
              % (f, len(str(s.D))))
    # the 25+4 replay split
    A.check(len(cert["accepted_25"]) == 25, "25 accepted forests")
    A.check(sorted(cert["nested_covered"]) == [10, 13, 25, 26], "4 nested closures")
    A.check(sorted(cert["price_closed"]) == [52, 60], "2 price closures")
    A.check(cert["scope"]["key_status"].startswith("key (11,16)"),
            "scope declares key (11,16) NOT closed")
    A.check("residual 16" in cert["scope"]["not_closed"],
            "scope declares the residual 16 not closed")

    print("\n" + "=" * 72)
    if A.failed:
        print("AUDIT 11x16-C: FAIL (%d passed, %d failed)" % (A.passed, len(A.failed)))
        for msg, det in A.failed:
            print("  FAIL: %s   %s" % (msg, det))
        return 1
    print("AUDIT 11x16-C: ALL %d CHECKS PASSED" % A.passed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
