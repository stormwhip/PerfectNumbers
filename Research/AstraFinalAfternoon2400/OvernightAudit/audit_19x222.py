#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit of Overnight19-222 (canonical (19,222), NON_CLOSED packet).

auditor-one (task-20).  Reads only REPORT.md / Overnight19222.json.gz /
VerifyBounds19222.py (logic review), the SHA-pinned frozen artifacts, and
recomputes everything with its own code (no worker/discovery imports).

Checks:
  1. exact first/second/third pivot domains (53/144, 47/192, 36/146,
     28/113, 14/60, 10/44) from geometric sums + lcm + Euler legality + size tail;
  2. the SHA-pinned reduction to the five residual branches, including an
     independent re-pricing of every overlay exclusion used;
  3. the five branch forests with my own parity-capacity DP and exact_leaf
     recurrence, exact integer comparisons (bounds strictly below 10^2400),
     and all 409 embedded ECPP chains independently replayed and consumed once;
  4. the conditional parity lemma D=k*g^2 (k squarefree) => N >= X*D^2/g^2 and
     the two threshold inequalities X*D^2 > B*G^2 (G = 10^51, 10^189);
  5. report/vacuous-check review.

Run:
  python -I -S -B -X int_max_str_digits=0 audit_19x222.py
Exit 0 iff all checks pass.
"""

import gzip
import json
import runpy
import sys
from hashlib import sha256
from math import gcd, isqrt, lcm, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASTRA = HERE.parent
DIR = ASTRA / "Overnight19-222"
REPO = HERE.parents[2]
PACKET = DIR / "Overnight19222.json.gz"
B = 10 ** 2400
T, R, U, V = 7579985624053, 3705121363, 3789992812027, 108501737266216818637411
BANS = ()                       # canonical root 19: no smaller banned roots
BRANCHES = [(1, 22, 2), (1, 22, 16), (18, 2, 10), (18, 22, 6), (18, 22, 10)]
FLOORS = {(1, 22, 2): 1605, (1, 22, 16): 2224, (18, 2, 10): 1714,
          (18, 22, 6): 2189, (18, 22, 10): 2311}

# my own primitives / forest transcription from the task-14 audit (reused code)
Bm = runpy.run_path(str(HERE / "audit_11x16_b.py"))
is_prime64 = Bm["is_prime64"]
certify_ecpp = Bm["certify_ecpp"]
St = Bm["St"]
Forest = Bm["Forest"]
exact_leaf = Bm["exact_leaf"]
validate_forest = Bm["validate_forest"]
floor10 = Bm["floor10"]
geometric = Bm["geometric"]
vp = Bm["vp"]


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


class Book:
    """Prime authentication from a pinned artifact: <2^64 deterministic MR,
    >=2^64 by my own replay of the embedded ECPP chain, or (for the frozen
    overlay artifacts) by the embedded Pocklington data, recursively."""

    def __init__(self, data):
        self.ecpp = data.get("ecpp", {})
        self.pock = data.get("pock", {})
        self.used = set()
        self.memo = {}

    def prime(self, q):
        if q < 2 ** 64:
            return is_prime64(q)
        key = str(q)
        if key in self.memo:
            return self.memo[key]
        if key in self.ecpp:
            self.used.add(key)
            r = certify_ecpp(q, self.ecpp[key])
            self.memo[key] = r
            return r
        if key in self.pock:
            fs = self.pock[key]
            F = prod((f ** e) for f, e, a in fs)
            ok = (F * F > q and (q - 1) % F == 0 and
                  all(self.prime(f) and pow(a, q - 1, q) == 1 and
                      gcd(pow(a, (q - 1) // f, q) - 1, q) == 1
                      for f, e, a in fs))
            self.memo[key] = ok
            return ok
        return False


# ------------------------------------------------------------------ frozen domain rule
def state31(row, bans=BANS):
    assert len(dict(row)) == len(row)
    x = prod(p ** a for p, a in row)
    total = prod(geometric(p, a) for p, a in row)
    s = total >> vp(total, 2)
    viable = (sum(a % 2 for _, a in row) <= 1 and
              all(a >= 1 and p not in bans and
                  (a % 2 == 0 or p % 4 == a % 4 == 1) and vp(s, p) <= a
                  for p, a in row) and
              not any(s % p == 0 for p in bans) and
              total <= 2 * x and lcm(x, s) <= B)
    return x, s, viable


def split_domain(row, pivot, bans=BANS):
    """All admissible exact exponents of the compulsory pivot below the tail."""
    x, s, valid = state31(row, bans)
    assert valid
    required = vp(s, pivot)
    assert required > 0
    l = lcm(x, s)
    live = {}
    f = required
    fixed_odd = any(e % 2 for _, e in row)

    def allowed(q, e):
        return e % 2 == 0 or (not fixed_odd and q % 4 == e % 4 == 1)

    while l * pivot ** (f - required) <= B:
        if allowed(pivot, f):
            new = row + ((pivot, f),)
            if state31(new, bans)[-1]:
                live[f] = new
        f += 1
    assert l * pivot ** (f - required) > B
    return live, f


def mr12(n):
    """Deterministic Miller-Rabin with the first 12 primes (valid below
    3.317e24, Sorenson-Webster), used for the 71-bit P of REPORT section 4."""
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if n < 2:
        return False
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


def exact_state(rows):
    """My Compose-convention exact state; returns (X, S, D) or None."""
    X = prod(q ** h for q, h in rows)
    A_ = prod(geometric(q, h) for q, h in rows)
    if sum(h % 2 for q, h in rows) > 1:
        return None
    if any(h % 2 and (q % 4 != 1 or h % 4 != 1) for q, h in rows):
        return None
    S = prod(geometric(q, h) // (2 if h % 2 else 1) for q, h in rows)
    if A_ > 2 * X or any(S % q ** (h + 1) == 0 for q, h in rows):
        return None
    D = S // gcd(X, S)
    if gcd(X, D) != 1 or X * D > B:
        return None
    return X, S, D


def main():
    raw = PACKET.read_bytes()
    A.check(sha256(raw).hexdigest() ==
            "11caf3a22e894ddd669cd454fa8b1f3aa0e864894bd48ba17dd2760e49dd831b",
            "packet SHA-256 = 11caf3a2...831b (matches REPORT.md)")
    A.check(len(raw) == 128533, "packet is 128533 bytes")
    packet = json.loads(gzip.decompress(raw))
    A.check(packet["frozen"] == "495c59f55456a70994ce7848487e0c4e262c1984",
            "frozen baseline commit recorded")
    A.check(packet["B_power10"] == 2400, "budget B = 10^2400")
    A.check(packet["constants"] == {"T": T, "R": R, "U": U, "V": V},
            "packet constants T,R,U,V match the report")
    A.check("NOT_CLOSED" in packet.get("status", ""),
            "packet status says NOT_CLOSED (%r)" % (packet.get("status"),))
    book = Book(packet)
    A.check(len(packet["ecpp"]) == 409, "409 embedded ECPP chains")

    # ------------------------------------------------------------ 1. constants
    A.sec("1  pivot constants and compulsions")
    A.check(is_prime64(T), "t = 7579985624053 prime")
    A.check(is_prime64(R), "r = 3705121363 prime")
    A.check(is_prime64(U), "U = 3789992812027 prime")
    A.check(book.prime(V),
            "V = 108501737266216818637411 prime (ECPP chain replayed)")
    A.check(T % 4 == 1, "t = 1 mod 4 (Euler-compatible)")
    sig19 = geometric(19, 222)
    A.check(sig19 % T == 0, "t | sigma(19^222)")
    A.check(sig19 % R == 0, "r | sigma(19^222)")
    A.check(geometric(T, 1) % U == 0, "U | sigma(t^1) = t+1")
    A.check(geometric(T, 18) % V == 0, "V | sigma(t^18)")

    # ------------------------------------------------------------ 2. domains
    A.sec("2  exact first/second/third pivot domains")
    first, first_tail = split_domain(((19, 222),), T)
    A.check(len(first) == 53, "first domain has 53 values (got %d)" % len(first))
    A.check(first_tail == 144, "first domain strict raw tail is 144 (got %d)"
            % first_tail)
    A.check(1 in first and 18 in first, "first domain contains the open exponents 1, 18")
    second = {}
    for f, want_n, want_tail in ((1, 47, 192), (18, 36, 146)):
        dom, tail = split_domain(((19, 222), (T, f)), R)
        second[f] = dom
        A.check(len(dom) == want_n,
                "second domain f=%d has %d values (got %d)"
                % (f, want_n, len(dom)))
        A.check(tail == want_tail,
                "second domain f=%d strict raw tail is %d (got %d)"
                % (f, want_tail, tail))
    A.check(22 in second[1] and 22 in second[18] and 2 in second[18],
            "open second exponents 22 (f=1), 2 and 22 (f=18) are live")
    third = {}
    for f, g, qq, want_n, want_tail in (
            (1, 22, U, 28, 113), (18, 2, V, 14, 60), (18, 22, V, 10, 44)):
        A.check(g in second[f], "second prefix (%d,%d) is live" % (f, g))
        dom, tail = split_domain(((19, 222), (T, f), (R, g)), qq)
        third[(f, g)] = (qq, dom)
        A.check(len(dom) == want_n,
                "third domain (%d,%d) has %d values (got %d)"
                % (f, g, want_n, len(dom)))
        A.check(tail == want_tail,
                "third domain (%d,%d) strict raw tail is %d (got %d)"
                % (f, g, want_tail, tail))

    # ------------------------------------------------------------ 3. reduction
    A.sec("3  SHA-pinned reduction to the five residual branches")
    sealed = packet["sealed_cover"]
    A.check(len(sealed) == 6, "six SHA-pinned sealed artifacts")
    parsed = {}
    for rec in sealed:
        art = Path(rec["path"])
        if not art.is_absolute():
            art = REPO / art
        art_raw = art.read_bytes()
        A.check(sha256(art_raw).hexdigest() == rec["sha256"],
                "sealed artifact hash %s" % rec["path"].split("/")[-1])
        parsed[rec["role"]] = json.loads(gzip.decompress(art_raw))
    frozen_thirds = parsed["thirds"]["cases"]
    frozen_children, frozen_left = {}, {}
    want_children = {(1, 22): 24, (18, 2): 7, (18, 22): 4}
    want_left = {(1, 22): 4, (18, 2): 7, (18, 22): 6}
    for key, (qq, dom) in third.items():
        row = frozen_thirds["%d:%d" % key]
        A.check(row["q"] == qq, "frozen tertiary pivot for %r matches" % (key,))
        ch = {int(z) for z in row["children"]}
        lf = {int(z) for z in row["left"]}
        A.check(not (ch & lf) and ch | lf == set(dom),
                "frozen tertiary partition of %r is exact (children+left=domain)" % (key,))
        A.check(len(ch) == want_children[key] and len(lf) == want_left[key],
                "frozen split for %r is %d children + %d left (REPORT table)"
                % (key, want_children[key], want_left[key]))
        frozen_children[key] = ch
        frozen_left[key] = lf
    # overlay exclusions, independently re-priced
    overlay_excl = {k: set() for k in third}
    role_book = {}
    for role in ("forest1", "forest2", "last12", "extra18", "minor1"):
        A.check("ecpp" in parsed[role], "sealed artifact %s carries its ECPP book" % role)
        role_book[role] = Book(parsed[role])
    n_overlay_checked = 0
    for role in ("forest1", "forest2", "last12", "extra18", "minor1"):
        for case in parsed[role]["cases"]:
            P4 = tuple(tuple(x) for x in case["prefix"])
            if len(P4) == 4 and P4[0] == (19, 222) and P4[1][0] == T and P4[2][0] == R:
                key = (P4[1][1], P4[2][1])
                if key in third and P4[3][0] == third[key][0]:
                    j = P4[3][1]
                    A.check(j in third[key][1],
                            "overlay exclusion %r j=%d is in the live domain" % (key, j))
                    overlay_excl[key].add(j)
                    # independent re-pricing of this accepted overlay exclusion
                    prefix = ((19, 222), (T, key[0]), (R, key[1]), (third[key][0], j))
                    st = exact_state(prefix)
                    ok = st is not None
                    A.check(ok, "overlay %r j=%d prefix is an exact legal state" % (key, j))
                    if ok:
                        roots, owners, head = case["forest"]
                        roots = [int(z) for z in roots]
                        owners = [(int(a), int(b)) for a, b in owners]
                        s = St(prefix)
                        try:
                            validate_forest(s, roots, owners, int(head),
                                            role_book[role].prime)
                            b1 = Forest(s, roots, owners, int(head)).lower()
                            b2 = exact_leaf(prefix, roots, owners, int(head))
                            A.check(b1 > B and b2 > B,
                                    "overlay %r j=%d forest bound > 10^2400 (floors %d/%d)"
                                    % (key, j, floor10(b1), floor10(b2)))
                            A.check(floor10(min(b1, b2)) == case["floor10"][0],
                                    "overlay %r j=%d floor matches artifact (%d)"
                                    % (key, j, case["floor10"][0]))
                            n_overlay_checked += 1
                        except AssertionError as ex:
                            A.check(False, "overlay %r j=%d forest validation"
                                    % (key, j), str(ex))
            elif (len(P4) == 3 and P4[0] == (19, 222) and P4[1][0] == T
                  and P4[2][0] == R and case.get("children")):
                key = (P4[1][1], P4[2][1])
                if key in third:
                    for c in case["children"]:
                        overlay_excl[key].add(int(c))
    A.check(n_overlay_checked == sum(len(v) for v in overlay_excl.values()),
            "every overlay exclusion used was independently re-priced (%d)"
            % n_overlay_checked)
    targets = {(1, 22): {2, 16}, (18, 2): {10}, (18, 22): {6, 10}}
    residual = set()
    for key, (qq, dom) in third.items():
        rest = set(dom) - frozen_children[key] - overlay_excl[key]
        A.check(rest == targets[key],
                "reduction %r leaves exactly %r (got %r)"
                % (key, sorted(targets[key]), sorted(rest)))
        residual |= {(key[0], key[1], j) for j in rest}
    A.check(residual == set(BRANCHES),
            "the five residual branches are exactly %r" % (sorted(residual)))
    A.check(len(packet["branches"]) == 5, "packet carries five branches")
    pkt = {(br["prefix"][1][1], br["prefix"][2][1], br["prefix"][3][1])
           for br in packet["branches"]}
    A.check(pkt == residual, "packet branch list equals the recomputed residual five")

    # ------------------------------------------------------------ 4. branch forests
    A.sec("4  five branch forests: own DP and exact integer comparisons")
    got_floors = {}
    for br in packet["branches"]:
        P = tuple(tuple(x) for x in br["prefix"])
        f, g = P[1][1], P[2][1]
        qq, j = P[3]
        key = (f, g, j)
        A.check(key in residual, "branch %r is one of the residual five" % (key,))
        st = exact_state(P)
        A.check(st is not None, "branch %r prefix is an exact legal state" % (key,))
        if st is None:
            continue
        X, S, D = st
        A.check(gcd(X, D) == 1 and X * D <= B, "branch %r: gcd(X,D)=1 and X*D<=B" % (key,))
        s = St(P)
        A.check((s.X, s.D) == (X, D) and not s.conflict,
                "branch %r: Compose state agrees" % (key,))
        roots = [int(z) for z in br["roots"]]
        owners = [(int(a), int(b)) for a, b in br["owners"]]
        head = int(br["head"])
        validate_forest(s, roots, owners, head, book.prime)
        A.check(True, "branch %r: forest structure/primes/roots validated" % (key,))
        b1 = Forest(s, roots, owners, head).lower()
        b2 = exact_leaf(P, roots, owners, head)
        A.check(b1 < B and b2 < B,
                "branch %r: both recurrences strictly below 10^2400 "
                "(floors %d/%d)" % (key, floor10(b1), floor10(b2)))
        A.check(floor10(b1) == FLOORS[key] and floor10(b2) == FLOORS[key],
                "branch %r: floor %d matches report/table" % (key, FLOORS[key]))
        A.check(floor10(b1) == int(br["floor10"]) and
                floor10(b2) == int(br["floor2_floor10"]),
                "branch %r: floor matches the packet" % (key,))
        A.check(b1 != B and b2 != B, "branch %r: bounds are not exactly 10^2400" % (key,))
        got_floors[key] = (floor10(b1), floor10(b2), 2400 - floor10(b1))
    A.check(len(got_floors) == 5, "all five branches re-priced")
    A.check(book.used == set(packet["ecpp"]),
            "all 409 ECPP chains used exactly once (used=%d, book=%d)"
            % (len(book.used), len(packet["ecpp"])))
    A.check(len(book.used) == 409, "exactly 409 ECPP chains consumed")

    # ------------------------------------------------------------ 5. conditional lemma
    A.sec("5  conditional parity lemma and thresholds")
    # identity D = k*g^2 with k squarefree => D^2/g^2 = D*k
    for k, g in ((3, 5), (15, 7), (105, 361), (11 * 23, 2 ** 4 * 3 ** 2)):
        D = k * g * g
        A.check(D // g ** 2 * g ** 2 == D and D * D // g ** 2 == D * k,
                "identity D=k*g^2 => D^2/g^2=D*k for k=%d,g=%d" % (k, g))
    for key, G in (((18, 22, 6), 10 ** 51), ((18, 22, 10), 10 ** 189)):
        P = ((19, 222), (T, key[0]), (R, key[1]), (V, key[2]))
        st = exact_state(P)
        A.check(st is not None, "conditional branch %r legal" % (key,))
        X, S, D = st
        A.check(gcd(X, D) == 1, "conditional branch %r: gcd(X,D)=1" % (key,))
        A.check(X * D * D > B * G * G,
                "conditional branch %r: X*D^2 > B*G^2 with G=10^%d"
                % (key, len(str(G)) - 1))
        Gmax = isqrt((X * D * D - 1) // B)
        A.check(G <= Gmax,
                "conditional branch %r: stated G=10^%d is within the exact "
                "admissible bound Gmax (floor10 %d)"
                % (key, len(str(G)) - 1, floor10(Gmax)))
        A.check((X * D * D) > B, "conditional branch %r: even G=1 inequality holds" % (key,))
        print("  [INFO] branch %r: X*D^2 digits %d, Gmax = 10^%d"
              % (key, len(str(X * D * D)), floor10(Gmax)))
    A.check("NON_CLOSED" in (DIR / "REPORT.md").read_text(encoding="utf8"),
            "REPORT.md states NON_CLOSED")
    A.check("no closure claim" in (DIR / "REPORT.md").read_text(encoding="utf8"),
            "REPORT.md says no closure claim")

    # ------------------------------------------------------------ 6. report hashes
    A.sec("6  report file hashes")
    names = {"VerifyBounds19222.py":
             "c8a764da9d1a55ed3b095e739ea61d5434827555c0728868b4702b79b9f3d180",
             "CheckBounds19222.py":
             "14183d363138e83dc25c40fab62c38bce368346f2921c970f11d63df276fc519",
             "Overnight19222.json.gz":
             "11caf3a22e894ddd669cd454fa8b1f3aa0e864894bd48ba17dd2760e49dd831b"}
    for name, dig in names.items():
        A.check(sha256((DIR / name).read_bytes()).hexdigest() == dig,
                "%s SHA-256 matches REPORT.md" % name)

    # ------------------------------------------------------------ 7. report table
    A.sec("7  report-table and obstruction arithmetic cross-checks")
    mass_digits = {(1, 22, 2): 1030, (1, 22, 16): 1382, (18, 2, 10): 1485,
                   (18, 22, 6): 1684, (18, 22, 10): 1868}
    small_primes = [3, 7, 11, 29, 127, 139, 307, 313, 2677, 9181, 629311, 130817]
    P_big = 2185310438950268819209
    small_hit = {p: False for p in small_primes}
    for br in packet["branches"]:
        P = tuple(tuple(x) for x in br["prefix"])
        key = (P[1][1], P[2][1], P[3][1])
        X, S, D = exact_state(P)
        A.check(len(str(X * D)) == mass_digits[key],
                "branch %r: base X*D has %d digits (REPORT table)"
                % (key, mass_digits[key]))
        # Euler role: f=1 => T^1 is the Euler row; f=18 => Euler external
        fixed = [q for q, h in P if h % 2]
        if key[0] == 1:
            A.check(fixed == [T] and T % 4 == 1,
                    "branch %r: Euler slot fixed at t (t=1 mod 4)" % (key,))
            A.check(D % T != 0, "branch %r: Euler t does not divide D" % (key,))
        else:
            A.check(fixed == [],
                    "branch %r: no fixed Euler row (Euler external -> lemma "
                    "hypothesis is a genuine condition)" % (key,))
        for p in small_primes:
            if D % p == 0:
                small_hit[p] = True
    A.check(all(small_hit.values()),
            "each prime named in REPORT section 4 divides at least one branch D")
    A.check(U * U + U + 1 == 3 * 7 * 313 * P_big,
            "Phi_3(U) = 3*7*313*P (REPORT section 4)")
    A.check(P_big < 3317044064679887385961981,
            "P = 2185310438950268819209 is inside the deterministic 12-base MR range")
    A.check(mr12(P_big), "P is prime by deterministic 12-base Miller-Rabin")
    # the two conditional branches are the two with the largest forced mass;
    # the other three have X*D^2 <= B, so no conditional exclusion at all.
    for br in packet["branches"]:
        P = tuple(tuple(x) for x in br["prefix"])
        key = (P[1][1], P[2][1], P[3][1])
        X, S, D = exact_state(P)
        if key in ((18, 22, 6), (18, 22, 10)):
            A.check(X * D * D > B, "branch %r: X*D^2 > B (conditional possible)" % (key,))
        else:
            A.check(X * D * D <= B,
                    "branch %r: X*D^2 <= B (no conditional exclusion; REPORT "
                    "restricts to the two largest-mass branches)" % (key,))

    print("\n" + "=" * 72)
    if A.failed:
        print("AUDIT 19x222: FAIL (%d passed, %d failed)" % (A.passed, len(A.failed)))
        for msg, det in A.failed:
            print("  FAIL: %s   %s" % (msg, det))
        return 1
    print("AUDIT 19x222: ALL %d INDEPENDENT CHECKS PASSED" % A.passed)
    return 0


if __name__ == "__main__":
    sys.setrecursionlimit(100000)
    sys.exit(main())
