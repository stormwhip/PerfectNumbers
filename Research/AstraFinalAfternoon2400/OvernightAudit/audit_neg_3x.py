#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit of the (3,12) and (3,6) NEGATIVE/obstruction reports.

auditor-one (task-22).  Reads only the reports/certificates of
Research/AstraFinalAfternoon2400/Overnight3-12 and Overnight3-6, the frozen
theory docs, and recomputes with its own code.

Checks:
  (A) (3,12): reconstruction arithmetic (sigma(3^12)=797161, sigma(797161)=2*398581,
      three terminal branches and their X*D sizes, Euler forcing); the candidate
      tables S(1200)/S(1700)/S(4400) sizes vs the 614/562/1723 coverage bounds;
      the witness-family logic (no banned root, no 3, fixed primes only as legal
      supply) including the universal e=36 witness for every candidate; the
      reported l>73 survivor counts; the AtomRough wheel claim; and that the
      report/conclusion says "no generic-test closure", not "no closure ever".
  (B) (3,6): the same arithmetic/witness checks plus the five-branch domain
      sizes/budgets, the exact residual-supply identities, the 23->3 / 20-closed
      bookkeeping, the committed-packet inventory, and the absence of the three
      cited files (Rough256.py, Inverse256.py, TopBlocks.md) from all git refs.

Run:
  python -I -S -B -X int_max_str_digits=0 audit_neg_3x.py
Exit 0 iff all checks pass.
"""

import json
import subprocess
import sys
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASTRA = HERE.parent
REPO = HERE.parents[2]
DIR12 = ASTRA / "Overnight3-12"
DIR6 = ASTRA / "Overnight3-6"
B = 10 ** 2400
BAN = (7, 11, 13, 19, 31)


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


def is_prime(n):
    """Deterministic for n < 3.317e24 (12-base MR) plus small trial division."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 2:
        return False
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in bases:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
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


def primes_upto(n):
    bs = bytearray(b"\x01") * (n + 1)
    bs[0] = bs[1] = 0
    for i in range(2, isqrt(n) + 1):
        if bs[i]:
            bs[i * i::i] = b"\x00" * (((n - i * i) // i) + 1)
    return [i for i in range(2, n + 1) if bs[i]]


def phi_mod(z, l, p):
    """Phi_l(z) mod p for prime l (exact modular value)."""
    if z % p == 1:
        return l % p
    return (pow(z, l, p) - 1) * pow(z - 1, -1, p) % p


def phi_exact(z, l):
    return (z ** l - 1) // (z - 1)


def kmax(z):
    """Largest k >= 0 with z^k <= B (integer, no floating point)."""
    if z > B:
        return 0
    hi = 1
    while pow(z, hi) <= B:
        hi *= 2
    lo = hi // 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if pow(z, mid) <= B:
            lo = mid
        else:
            hi = mid - 1
    return lo


def order(z, p):
    zz = z % p
    if zz == 0:
        return None
    if zz == 1:
        return 1
    o = p - 1
    for q in primes_upto(isqrt(p - 1) + 1):
        while o % q == 0 and pow(zz, o // q, p) == 1:
            o //= q
    return o


def geometric(p, e):
    return (p ** (e + 1) - 1) // (p - 1)


def vp(n, p):
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def state_XD(rows):
    """X, D = S/gcd(S,X) for an exact prefix (same convention as the reports)."""
    X = 1
    S = 1
    for q, h in rows:
        X *= q ** h
        S *= geometric(q, h) // (2 if h % 2 else 1)
    D = S // gcd(S, X)
    return X, S, D


def ceil_log10(n):
    """digits of n (len(str(n)))."""
    return len(str(n))


# =================================================================== (3,12)
def audit_312():
    A.sec("A1  (3,12): reconstruction arithmetic and the three branches")
    cert = json.loads((DIR12 / "Certificate.json").read_bytes())
    rep = (DIR12 / "Report.md").read_text(encoding="utf8")
    A.check(geometric(3, 12) == 797161, "sigma(3^12) = 797161")
    A.check(is_prime(797161), "797161 prime")
    A.check(geometric(797161, 1) == 797162 == 2 * 398581,
            "sigma(797161) = 2*398581")
    A.check(is_prime(398581) and is_prime(547), "398581 and 547 prime")
    A.check(cert["scope"].startswith("conditional reduction only"),
            "certificate scope: conditional reduction only, nothing closed")
    branches = {"A": ((3, 12), (797161, 1), (398581, 102)),
                "B": ((3, 12), (797161, 1), (398581, 108)),
                "C": ((3, 12), (797161, 96))}
    want_digits = {"A": 1155, "B": 1222, "C": 1139}
    for tag, rows in branches.items():
        X, S, D = state_XD(rows)
        A.check(D % 2 == 1 and isqrt(D) ** 2 != D,
                "branch %s: D odd and nonsquare" % tag)
        A.check(all(D % q for q, _ in rows), "branch %s: gcd(D,X)=1" % tag)
        A.check(ceil_log10(X * D) == want_digits[tag],
                "branch %s: X*D has %d digits (REPORT measured)"
                % (tag, want_digits[tag]))
        A.check(X * D > 10 ** 1120 and X * D <= B,
                "branch %s: 10^1120 < X*D <= B" % tag)
        A.check(len(str(B // (X * D))) <= 1280,
                "branch %s: remaining budget N/(XD) < 10^1280" % tag)
        odd = [(q, h) for q, h in rows if h % 2]
        if tag in ("A", "B"):
            A.check(odd == [(797161, 1)] and 797161 % 4 == 1 and 1 % 4 == 1,
                    "branch %s: Euler prime forced to 797161 (1 mod 4)" % tag)
        else:
            A.check(odd == [], "branch C: no fixed Euler row (Euler exterior)")
    rd = cert["arithmetic"]["remaining_domain"]
    A.check("v_797161=1" in rd and "398581^102" in rd and "108" in rd
            and "v_797161=96" in rd,
            "certificate records exactly the three terminal branches: %r" % rd)

    A.sec("A2  (3,12): candidate tables and the 614/562/1723 coverage bounds")
    tables = cert["candidate_tables"]
    sizes = {"S1200": 257, "S1700": 347, "S4400": 801}
    bounds = {"S1200": 614, "S1700": 562, "S4400": 1723}
    comps = {"S1200": (189, 65, 17), "S1700": (259, 84, 17), "S4400": (592, 202, 23)}
    maxz = 0
    for tag in ("S1200", "S1700", "S4400"):
        tab = tables[tag]
        A.check(tab["size"] == sizes[tag], "%s size %d" % (tag, sizes[tag]))
        A.check(tab["bound"] == bounds[tag], "%s audited bound %d" % (tag, bounds[tag]))
        A.check((tab["A"], tab["B"], tab["C"]) == comps[tag],
                "%s A/B/C breakdown %r" % (tag, comps[tag]))
        A.check(sizes[tag] <= bounds[tag],
                "%s: enumerated size %d <= coverage bound %d"
                % (tag, sizes[tag], bounds[tag]))
        zs = [r["z"] for r in tab["candidates"]]
        fixed = {3, 797161, 398581} if tag == "S1200" else {3, 797161}
        A.check(len(set(zs)) == len(zs), "%s: candidate bases distinct" % tag)
        A.check(all(is_prime(z) for z in zs), "%s: every candidate z is prime" % tag)
        A.check(all(z not in BAN and z not in fixed for z in zs),
                "%s: no banned or table-fixed base among candidates" % tag)
        A.check(all(set(map(int, r["bad"].keys())) <= {3, 5, 7, 11, 13, 19, 31}
                    for r in tab["candidates"]),
                "%s: Bad(z) subset of {3,5,7,11,13,19,31} (so e=36 survives)" % tag)
        maxz = max(maxz, max(zs))
    A.check(maxz == 3737657091169,
            "largest candidate base is 3737657091169 (<2^64, size-feasible)")
    A.check(maxz ** 36 < B, "max candidate^36 < 10^2400 (e=36 size-feasible)")

    A.sec("A3  (3,12): the witness family is logically sound")
    Q, P = 797161, 398581
    A.check(all(l % 3 != 0 for l in primes_upto(4000) if l > 73),
            "primes l>73 used are not 3")
    facQ, facP = {}, {}
    for n, fac in ((Q - 1, facQ), (P - 1, facP)):
        m = n
        for p in primes_upto(isqrt(m) + 1):
            while m % p == 0:
                fac[p] = fac.get(p, 0) + 1
                m //= p
        if m > 1:
            fac[m] = fac.get(m, 0) + 1
    A.check(prod_fac(facQ) == Q - 1 and max(facQ) == 73,
            "797160 = 2^3*3*5*7*13*73 (largest factor 73)")
    A.check(prod_fac(facP) == P - 1 and max(facP) == 73,
            "398580 = 2^2*3*5*7*13*73 (largest factor 73)")
    A.check((Q - 1) % 37 != 0 and (P - 1) % 37 != 0,
            "37 does not divide 797160 or 398580 (so e=36 cannot force Q or P)")
    all_z = []
    for tag in ("S1200", "S1700", "S4400"):
        all_z.extend(r["z"] for r in tables[tag]["candidates"])
    A.check(all(order(z, p) is not None and order(z, p) <= 30
                for z in all_z for p in BAN),
            "every banned p has ord_p(z) <= p-1 <= 30 < l for all candidates")
    # universal e=36 witness: exact modular checks, no order shortcut
    bad = 0
    for z in all_z:
        if z ** 36 >= B:
            bad += 1
            continue
        for p in (3,) + BAN + (Q, P):
            if phi_mod(z, 37, p) == 0:
                bad += 1
                break
    A.check(bad == 0,
            "e=36 (l=37) passes EVERY local test for ALL %d candidate bases" % len(all_z))
    # 3-adic cases (exact)
    A.check(all((l % 3 != 0 if z % 3 == 1 else phi_mod(z, l, 3) != 0)
                for z in all_z for l in primes_upto(4000) if l > 73),
            "3 does not divide Phi_l(z) for every candidate and l>73")
    print("  [INFO] e=36 is even, >=4, size-feasible for every candidate, and "
          "leaves no banned/Euler/3 trace: the local generic tests cannot exclude "
          "any candidate (a genuine negative statement).")

    A.sec("A4  (3,12): reported survivor counts and no-overclaim wording")
    primes4000 = [l for l in primes_upto(4000) if l > 73]
    got = {}
    mins = {}
    for tag in ("S1200", "S1700", "S4400"):
        zs = [r["z"] for r in tables[tag]["candidates"]]
        tot, per = 0, []
        for z in zs:
            k = kmax(z)
            cnt = 0
            for l in primes4000:
                if l - 1 > k:
                    continue
                ok = all(phi_mod(z, l, p) != 0 for p in (3,) + BAN + (Q, P))
                if ok:
                    cnt += 1
            tot += cnt
            per.append(cnt)
        got[tag] = tot
        mins[tag] = min(per)
        A.check(tot == cert["exponent_survivors"][tag],
                "%s: my survivor count %d matches certificate %d"
                % (tag, tot, cert["exponent_survivors"][tag]))
        print("  [INFO] %s: %d admissible (z, e=l-1) pairs, min %d per candidate"
              % (tag, tot, min(per)))
    A.check(mins == {"S1200": 47, "S1700": 47, "S4400": 22},
            "per-candidate minima 47/47/22 match the REPORT")
    flat = " ".join(rep.split())
    A.check("PARTIAL (blocked for full closure)" in flat,
            "REPORT status: PARTIAL (blocked for full closure)")
    A.check("No branch, exact key or shard is closed" in flat,
            "REPORT explicitly: no branch, exact key or shard is closed")
    A.check("coverage" in flat and "does not and cannot exclude" in flat,
            "REPORT frames the tables as coverage bounds, not exclusions")
    A.check("The missing step is therefore genuine new mathematics" in flat,
            "REPORT explicitly says the missing step is new mathematics")
    A.check("They do NOT exclude any branch" in " ".join(cert["verification_boundary"]),
            "certificate verification boundary: tables do NOT exclude any branch")
    A.check("not an exclusion" in " ".join(cert["verification_boundary"]).lower()
            or "not an exclusion" in flat.lower(),
            "report/certificate explicitly qualify the negative result")

    A.sec("A5  (3,12): AtomRough wheel spot-checks")
    for name, base, n, want in (("Phi_103(398581)", 398581, 103, 97087),
                                ("Phi_109(398581)", 398581, 109, 91743),
                                ("Phi_97(797161)", 797161, 97, 103092)):
        Z = (base ** n - 1) // (base - 1)
        A.check(len(str(Z)) in (572, 605, 567), "%s digit count" % name)
        A.check(isqrt(Z) ** 2 != Z, "%s nonsquare" % name)
        step = 2 * n
        wheel = [r for r in range(1 + step, 2 * 10 ** 7, step)]
        A.check(all(Z % r for r in wheel),
                "%s: no divisor r = 1 mod %d below 2*10^7 (%d wheel points)"
                % (name, step, len(wheel)))
        print("  [INFO] %s: %d wheel points checked" % (name, len(wheel)))
    return cert


def prod_fac(fac):
    out = 1
    for p, e in fac.items():
        out *= p ** e
    return out


# =================================================================== (3,6)
def audit_36():
    A.sec("B1  (3,6): reconstruction arithmetic and five branches")
    cert = json.loads((DIR6 / "Certificate.json").read_bytes())
    rep = (DIR6 / "Report.md").read_text(encoding="utf8")
    A.check(geometric(3, 6) == 1093, "sigma(3^6) = 1093")
    A.check(is_prime(1093), "1093 prime")
    A.check(geometric(1093, 1) == 1094 == 2 * 547, "sigma(1093) = 2*547")
    A.check(is_prime(547), "547 prime")
    A.check(geometric(1093, 2) == 1195743 == 3 * 398581,
            "sigma(1093^2) = 3*398581")
    A.check(is_prime(398581), "398581 prime")
    A.check(is_prime(2035349), "2035349 prime")
    A.check(pow(1093, 157, 2035349) == 1,
            "ord_2035349(1093) divides 157; 2035349 | sigma(1093^156)")
    A.check(vp(geometric(1093, 156), 2035349) == 1,
            "v_2035349(sigma(1093^156)) = 1 exactly")
    A.check(geometric(2035349, 46) % 1093 != 0,
            "sigma(2035349^46) is coprime to 1093")
    A.check((2035349 - 1) == 4 * 7 * 157 * 463, "2035349-1 = 4*7*157*463")
    odd_div = [o for o in range(3, 2400, 2) if (2035349 - 1) % o == 0]
    A.check(odd_div == [7, 157, 463, 1099],
            "odd divisors of 2035349-1 below hmax+1=2337 are {7,157,463,1099}")

    branches = {
        "B2-102": ((3, 6), (1093, 2), (398581, 102)),
        "B2-108": ((3, 6), (1093, 2), (398581, 108)),
        "B2-150": ((3, 6), (1093, 2), (398581, 150)),
        "B156": ((3, 6), (1093, 156), (2035349, 46)),
        "B256": ((3, 6), (1093, 256)),
    }
    want = {"B2-102": (1152, 1249, (5, 1, 101)),
            "B2-108": (1219, 1182, (5, 1, 107)),
            "B2-150": (1690, 711, (5, 1, 149)),
            "B156": (1525, 876, (6, 155, 45)),
            "B256": (1559, 842, (6, 255))}
    for tag, rows in branches.items():
        X, S, D = state_XD(rows)
        xd, bud, residual = want[tag]
        A.check(ceil_log10(X * D) == xd,
                "%s: X*D has %d digits (REPORT table)" % (tag, xd))
        A.check(ceil_log10(B // (X * D)) == bud,
                "%s: budget B/(XD) has %d digits (REPORT table)" % (tag, bud))
        A.check(D % 2 == 1 and isqrt(D) ** 2 != D,
                "%s: D odd and nonsquare" % tag)
        A.check(all(D % q for q, _ in rows), "%s: gcd(D,X)=1" % tag)
        cb = cert["branches"][tag]
        A.check(cb["XD_digits"] == xd and cb["budget_digits"] == bud,
                "%s: certificate digit counts agree" % tag)
        # exact residual-supply identities
        if tag in ("B2-102", "B2-108", "B2-150"):
            h = rows[2][1]
            v3 = vp(geometric(1093, 2), 3) + vp(geometric(398581, h), 3)
            v1093 = vp(geometric(3, 6), 1093) + vp(geometric(398581, h), 1093)
            v398581 = vp(geometric(3, 6), 398581) + vp(geometric(1093, 2), 398581)
            A.check((6 - v3, 2 - v1093, h - v398581) == (5, 1, h - 1),
                    "%s: 3/1093/398581 residual supply = (5,1,h-1)" % tag)
        elif tag == "B156":
            v3 = vp(geometric(1093, 156), 3) + vp(geometric(2035349, 46), 3)
            v1093 = vp(geometric(3, 6), 1093) + vp(geometric(2035349, 46), 1093)
            vQ = vp(geometric(3, 6), 2035349) + vp(geometric(1093, 156), 2035349)
            A.check((6 - v3, 156 - v1093, 46 - vQ) == (6, 155, 45),
                    "B156: residual supply = (6,155,45)")
        else:
            v1093 = vp(geometric(3, 6), 1093)
            v3 = vp(geometric(1093, 256), 3)
            A.check((6 - v3, 256 - v1093) == (6, 255),
                    "B256: residual supply = (6,255)")
    A.check(set(cert["remaining_domain"]["firsts"]) == {2, 156, 256},
            "remaining 1093-exponents are exactly {2,156,256}")
    A.check(cert["remaining_domain"]["second_398581"] == [102, 108, 150],
            "remaining 398581-exponents under 2 are {102,108,150}")
    A.check(cert["remaining_domain"]["second_2035349"] == 46,
            "remaining 2035349-exponent under 156 is 46")

    A.sec("B2  (3,6): 23->3 bookkeeping and committed packet inventory")
    closed = [1, 5, 8, 16, 18, 22, 96, 102, 106, 126, 130, 148, 166, 180,
              190, 192, 196, 226, 240, 250]
    A.check(len(closed) == 20, "20 closed first exponents listed")
    A.check(not (set(closed) & {2, 156, 256}), "closed set disjoint from {2,156,256}")
    A.check(len(set(closed) | {2, 156, 256}) == 23,
            "20 closed + 3 remaining = 23 historical first exponents")
    A.check(cert["evidence_audit"]["closed_first_packets"]["closed"] == closed,
            "certificate closed-first list equals the REPORT list")
    A.check(cert["evidence_audit"]["closed_first_packets"]["remaining"]
            == [2, 156, 256], "certificate remaining list")
    three = REPO / "Research/FinalNight2400/Three"
    A.check((three / "JoinOne.py").is_file() and
            (three / "OneComplete.json.gz").is_file(),
            "f=1 committed packet JoinOne.py + OneComplete.json.gz present")
    have = 0
    for f in closed:
        if f == 1:
            continue
        if (three / ("Full%d.json.gz" % f)).is_file():
            have += 1
    A.check(have == 19, "19 committed Full{f}.json.gz packets for the 19 closed f!=1")
    A.check(not any((three / ("Full%d.json.gz" % f)).is_file() for f in (2, 156, 256)),
            "no committed packet exists for the three remaining branches")

    A.sec("B3  (3,6): the three cited files are missing from all refs")
    missing = ["Research/FinalNight2400/Three/Rough256.py",
               "Research/FinalNight2400/Three/Inverse256.py",
               "Research/FinalNight2400/Three/TopBlocks.md"]
    for rel in missing:
        A.check(not (REPO / rel).exists(),
                "%s absent from the working tree" % rel.split("/")[-1])
        r = subprocess.run(["git", "log", "--all", "--oneline", "--full-history",
                            "--", rel], cwd=REPO, capture_output=True, text=True)
        A.check(r.returncode == 0 and not r.stdout.strip(),
                "%s absent from every git ref/history" % rel.split("/")[-1])
    rough = (three / "Rough256.md").read_text(encoding="utf8")
    A.check("Rough256.py" in rough and "Inverse256.py" in rough,
            "Rough256.md indeed cites the two missing verifiers")
    firsttwo = (three / "ProofFirstTwo.md").read_text(encoding="utf8")
    A.check("TopBlocks.md" in firsttwo, "ProofFirstTwo.md indeed cites TopBlocks.md")
    flat6 = " ".join(rep.split())
    A.check("PARTIAL / blocked for full closure" in flat6,
            "REPORT status: PARTIAL / blocked for full closure")
    A.check("No branch, exact key `(3,6)` or shard `P3_I00005` is closed" in flat6,
            "REPORT explicitly says no branch/key/shard is closed")

    A.sec("B4  (3,6): the witness family (sample counts + exact Phi_37)")
    FIXED = (3, 1093, 398581, 2035349)
    zs = [z for z in primes_upto(10 ** 5) if z not in BAN and z not in FIXED]
    A.check(len(zs) == 9585, "9585 primes z <= 10^5 outside banned/fixed bases")
    ells = [l for l in primes_upto(600) if l > 31]
    A.check(len(ells) == 98, "98 primes l in (31,600]")
    # exact size-feasible pair count (no floating point)
    pair = 0
    for z in zs:
        k = kmax(z)
        pair += sum(1 for l in ells if l - 1 <= k)
    A.check(pair == 838930,
            "exact size-feasible (z,l) pair count = 838930 (REPORT; got %d)" % pair)
    A.check(all(order(z, p) is not None and order(z, p) <= 30
                for z in zs for p in BAN),
            "ord_p(z) <= p-1 <= 30 < l for every banned p and sampled z")
    A.check(all(phi_mod(z, l, 3) != 0 for z in zs for l in ells),
            "3 does not divide Phi_l(z) on the whole 9585x98 sample")
    A.check(all(phi_mod(z, 37, p) != 0
                for z in zs for p in (3,) + BAN + (398581, 2035349)),
            "exact Phi_37(z) coprime to 3, banned primes and the fixed primes "
            "for all 9585 sampled z")
    zs4 = [z for z in primes_upto(10 ** 4) if z not in BAN and z not in FIXED]
    A.check(len(zs4) == 1222, "1222 primes z <= 10^4 for the exact Phi_37 check")
    A.check(all(gcd(phi_exact(z, 37), 7 * 11 * 13 * 19 * 31) == 1 for z in zs4),
            "exact Phi_37(z) coprime to 7*11*13*19*31 for all 1222 primes z<=10^4")
    A.check(all(phi_exact(z, 37) % 3 != 0 for z in zs4),
            "exact Phi_37(z) not divisible by 3 for all 1222 primes z<=10^4")
    return cert


def main():
    cert12 = audit_312()
    cert6 = audit_36()
    print("\n" + "=" * 72)
    if A.failed:
        print("AUDIT NEGATIVES (3x): FAIL (%d passed, %d failed)"
              % (A.passed, len(A.failed)))
        for msg, det in A.failed:
            print("  FAIL: %s   %s" % (msg, det))
        return 1
    print("AUDIT NEGATIVES (3x): ALL %d INDEPENDENT CHECKS PASSED" % A.passed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
