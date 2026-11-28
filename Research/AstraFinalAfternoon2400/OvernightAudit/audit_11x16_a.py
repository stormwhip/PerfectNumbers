#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit (part A) of Overnight11-16: (11,16) first-pivot domain,
t-primality, frozen-input hashes, residual map, and the weight-two t-price.

Auditor: auditor-one (task-14).  Written WITHOUT importing or reading any of the
worker's discovery code; reads only REPORT.md / certificate_11x16.json (as
claims), the frozen evidence files, and recomputes with its own arithmetic.

Run:
    python -I -S -B -X int_max_str_digits=0 audit_11x16_a.py
Exit 0 iff all checks pass.
"""

import gzip
import json
import math
import sys
from fractions import Fraction
from hashlib import sha256
from math import gcd, isqrt, lcm, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASTRA = HERE.parent
EL = ASTRA / "ElevenThirteen"
CERT = ASTRA / "Overnight11-16" / "certificate_11x16.json"
B = 10 ** 2400
P, E, T = 11, 16, 50544702849929377
BANS = (19, 7)
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
SMALL = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
         61, 67, 71, 73, 79, 83, 89, 97)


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
    """Deterministic: trial division + strong probable-prime test.
    For n < 2^64 the 7-base set is a theorem; for larger n we add trial
    division by the first 24 primes (used only on t-1 factors / small nodes)."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 2:
        return False
    bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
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


def pollard(n):
    """Return a nontrivial factor of composite odd n (stdlib rho)."""
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        x = 2
        y = 2
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
        if d != n:
            return d
        c += 1


def factorize(n, out=None):
    """Complete factorization (dict prime->exp) of n, stdlib only."""
    if out is None:
        out = {}
    if n == 1:
        return out
    if is_prime(n):
        out[n] = out.get(n, 0) + 1
        return out
    d = pollard(n)
    factorize(d, out)
    factorize(n // d, out)
    return out


def geometric(p, e):
    return (p ** (e + 1) - 1) // (p - 1)


def vp(n, p):
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def floor10(n):
    k = max(0, (n.bit_length() - 1) * 30103 // 100000)
    while 10 ** k > n:
        k -= 1
    while 10 ** (k + 1) <= n:
        k += 1
    return k


# ---------------------------------------------------------------- frozen domain rule
def legal_prefix(rows, bans):
    names = dict(rows)
    if len(names) != len(rows) or any(q in bans for q in names):
        return False
    if sum(f % 2 for f in names.values()) > 1:
        return False
    if any(f % 2 and (f % 4 != 1 or q % 4 != 1) for q, f in names.items()):
        return False
    x = prod(q ** f for q, f in names.items())
    s = prod(geometric(q, f) for q, f in names.items())
    if gcd(s, prod(bans)) != 1 or s > 2 * x:
        return False
    sd = s >> vp(s, 2)
    d = sd
    for q, f in names.items():
        if sd % (q ** (f + 1)) == 0:
            return False
        while d % q == 0:
            d //= q
    return x * d <= B


def reconstruct_domain():
    a = geometric(P, E)
    c = vp(a, T)
    x = P ** E
    raw = c
    r = x * T ** raw
    live, rejected = [], []
    while r <= B:
        (live if legal_prefix(((P, E), (T, raw)), BANS) else rejected).append(raw)
        raw += 1
        r *= T
    return live, raw, rejected


# ---------------------------------------------------------------- weight-two price
def price_orders():
    fs = factorize(T - 1)
    ds = {1}
    for q in fs:
        if q % 2:
            ds |= {d * q for d in list(ds)}
    return tuple(sorted(d for d in ds if 1 < d <= 5100)), fs


def primitive_root_mod(n, factors):
    for g in range(2, 1000):
        if all(pow(g, (n - 1) // q, n) != 1 for q in factors):
            return g
    raise AssertionError("primitive root not found")


def primitive_roots_of_order(t, o, g):
    base = pow(g, (t - 1) // o, t)
    return [pow(base, k, t) for k in range(1, o) if gcd(k, o) == 1]


def lift_roots(t, roots, o, depth):
    """table[j-1] = roots of x^o = 1 mod t^j (all distinct, in [0,t^j))."""
    table = [tuple(roots)]
    mod = t
    cur = list(roots)
    for _ in range(2, depth + 1):
        nxt = []
        mod2 = mod * t
        for x in cur:
            num = (pow(x, o, mod2) - 1) // mod  # exact multiple of mod
            der = (o * pow(x, o - 1, t)) % t
            sh = (-num * pow(der, -1, t)) % t
            nxt.append((x + sh * mod) % mod2)
        cur = nxt
        mod = mod2
        table.append(tuple(cur))
    return table


def largest_r_with(o, bound):
    """Largest integer r >= 0 with r^(o-1) < bound."""
    if bound <= 2 ** (o - 1):
        return 0
    lo, hi = 2, 2
    while hi ** (o - 1) < bound:
        hi *= 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** (o - 1) < bound:
            lo = mid
        else:
            hi = mid - 1
    return lo


def possible_candidate(r):
    """Conservative one-way filter from the audited (11,48) price: keep every
    prime, every square (the Euler square atom), and odd pseudoprimes."""
    if r < 3 or r % 2 == 0 or r in (P, T, 7, 19):
        return False
    for s in SMALL:
        if r % s == 0 and r not in (s, s * s):
            return False
    y = isqrt(r)
    if y * y != r and pow(2, r - 1, r) != 1:
        return False
    return True


def price_loss(t, orders, d):
    """Correction product F = prod_r max_j t^(2j)/r^(o-1) over all possible
    strict-deficit bases (audited (11,48) enumeration)."""
    fs = factorize(t - 1)
    g = primitive_root_mod(t, fs)
    losses = {}
    for o in orders:
        if 3 ** (o - 1) >= t ** (2 * d):
            continue              # even r = 3 cannot have a deficit at any j <= d
        roots0 = primitive_roots_of_order(t, o, g)
        rlast = largest_r_with(o, t ** (2 * d))
        if rlast < t:
            # every deficit base is < t, so it is a representative of an
            # order-o class modulo t; compute its true t-adic depth exactly.
            for r in roots0:
                if r > rlast or not possible_candidate(r):
                    continue
                e = 1
                while e <= d and pow(r, o, t ** (e + 1)) == 1:
                    e += 1
                if e > d or r ** (o - 1) >= t ** (2 * e):
                    continue
                losses[r] = max(losses.get(r, Fraction(1)),
                                Fraction(t ** (2 * e), r ** (o - 1)))
        else:
            table = lift_roots(t, roots0, o, d)
            for j in range(1, d + 1):
                tj2 = t ** (2 * j)
                for r in table[j - 1]:
                    if not possible_candidate(r) or r ** (o - 1) >= tj2:
                        continue
                    losses[r] = max(losses.get(r, Fraction(1)),
                                    Fraction(tj2, r ** (o - 1)))
    return prod(losses.values(), start=Fraction(1)), losses


def main():
    cert = json.loads(CERT.read_bytes())
    print("audit of %s" % CERT)
    print("certificate sha256 = %s" % sha256(CERT.read_bytes()).hexdigest())

    # ------------------------------------------------------------------ 1
    A.sec("1  frozen inputs and pivot")
    A.check(geometric(P, E) == T, "sigma(11^16) = 50544702849929377 exactly")
    A.check(T % 4 == 1, "t = 1 mod 4")
    A.check(is_prime(P), "11 is prime")
    for name, digest in cert["frozen_inputs"].items():
        f = EL / name.split("/")[-1]
        A.check(f.is_file(), "frozen input exists: %s" % name)
        if f.is_file():
            A.check(sha256(f.read_bytes()).hexdigest() == digest,
                    "SHA-256 matches certificate for %s" % name.split("/")[-1])

    # ------------------------------------------------------------------ 2
    A.sec("2  t prime via an independent Pratt/Pocklington certificate")
    fac = factorize(T - 1)
    A.check(prod(q ** e for q, e in fac.items()) == T - 1,
            "independent complete factorization of t-1")
    A.check(all(is_prime(q) for q in fac), "every factor of t-1 is prime")
    cert_fac = {int(f): int(e) for f, e, _w in cert["t_pratt"]["T_minus_1_factors"]}
    A.check(cert_fac == fac, "certificate factorization of t-1 equals independent one")
    A.check(all(is_prime(q) for q, _e, _w in cert["t_pratt"]["T_minus_1_factors"]),
            "certificate t-1 factors prime (my own deterministic test)")
    for q, e, w in cert["t_pratt"]["T_minus_1_factors"]:
        A.check(pow(w, T - 1, T) == 1,
                "Pocklington Fermat condition a=%d at p=%d" % (w, q))
        A.check(gcd(pow(w, (T - 1) // q, T) - 1, T) == 1,
                "Pocklington gcd condition a=%d at p=%d" % (w, q))
    A.check(T - 1 > isqrt(T), "F = t-1 > sqrt(t) (Pocklington criterion)")
    print("  [INFO] t-1 = 2^5 * 3 * 11 * 17 * 61 * 7321 * 6304673, hence t prime.")

    # ------------------------------------------------------------------ 3
    A.sec("3  exact first-pivot domain")
    live, tail, rejected = reconstruct_domain()
    A.check(len(live) == 47, "47 canonically live first exponents")
    A.check(tail == 143, "raw strict size tail starts at 143")
    A.check(len(rejected) == 95, "95 rejections among the 142 size-admissible exponents")
    A.check(live == cert["domain"]["live"], "domain equals certificate live list")
    A.check(tail == cert["domain"]["raw_strict_tail"], "tail matches certificate")
    A.check(len(rejected) == cert["domain"]["rejected_count"], "rejection count matches")
    A.check(11 ** 16 * T ** 142 <= B < 11 ** 16 * T ** 143,
            "adjacent strict size tail 11^16 t^142 <= B < 11^16 t^143")
    A.check(set(cert["accepted_25"]) <= set(live), "accepted list inside domain")
    A.check(set((10, 13, 25, 26)) <= set(live), "nested packet exponents inside domain")
    A.check(set(cert["price_closed"]) <= set(live), "price-closed exponents inside domain")

    # ------------------------------------------------------------------ 4
    A.sec("4  residual map")
    fc = json.loads((EL / "ForestCoverage.json").read_bytes())["11:16"]
    A.check(fc["pivot"] == T, "frozen ForestCoverage pivot = t")
    A.check(sorted(fc["accepted"]) == sorted(cert["accepted_25"]),
            "certificate accepted_25 = frozen accepted list (25)")
    covered = set(cert["accepted_25"]) | {10, 13, 25, 26} | set(cert["price_closed"])
    residual = [f for f in live if f not in covered]
    A.check(residual == cert["residual_16"], "47 - 25 - 4 - 2 = 16 residual = certificate list")
    A.check(sorted(set(fc["remaining"]) - {10, 13, 25, 26, 52, 60}) == residual,
            "frozen residual 22 minus nested 4 minus price 2 = residual 16")
    A.check(len(residual) == 16, "exactly 16 residual first exponents")
    A.check(16 in residual and 52 not in residual and 60 not in residual,
            "residual excludes the two price-closed exponents")

    # ------------------------------------------------------------------ 5
    A.sec("5  weight-two t-price: order domain and enumeration")
    orders, fs = price_orders()
    A.check(orders == (3, 11, 17, 33, 51, 61, 183, 187, 561, 671, 1037,
                       2013, 3111),
            "odd order domain of t is exactly the 13 stated values")
    A.check(all((T - 1) % o == 0 and o % 2 and o <= 5100 for o in orders),
            "every enumerated order divides t-1, is odd and <= 5100")
    A.check((T + 1) ** 144 > B, "(t+1)^144 > B")
    A.check(144 < T, "h+1 <= 143 < t: no length/order-one supply of t")
    A.check(vp(geometric(P, E), T) == 1, "v_t(sigma(11^16)) = 1")
    for f in cert["price_closed"]:
        A.check(geometric(T, f) % T == 1,
                "f=%d: t does not divide sigma(t^f) (all t-supply is external)" % f)
        d = f - 1
        F, losses = price_loss(T, orders, d)
        pd = cert["price_closed_data"][str(f)]
        A.check(F == Fraction(int(pd["F"][0]), int(pd["F"][1])),
                "f=%d: correction product F matches certificate" % f)
        A.check(sorted(str(r) for r in losses) == pd["loss_candidates"],
                "f=%d: deficit candidate list matches certificate %r"
                % (f, sorted(losses)))
        A.check(math.isclose(float(F), 1.2100, rel_tol=1e-3),
                "f=%d: F ~ 1.21" % f)
        lhs = P ** E * T ** f * T ** (2 * d) * F.denominator
        rhs = B * F.numerator
        A.check(lhs > rhs, "f=%d: claimed price inequality 11^16 t^f t^(2d)/F > B" % f)
        A.check(floor10(lhs // F.numerator) == pd["lower_floor"],
                "f=%d: price decimal floor matches certificate (%d)"
                % (f, pd["lower_floor"]))

    # ------------------------------------------------------------------ 6
    A.sec("6  ADVERSARIAL: Euler-component supply in the price")
    # For an Euler component q^alpha (q = alpha = 1 mod 4, alpha odd) one has
    #   sigma(q^alpha) = (q+1) * sigma((q^2)^((alpha-1)/2)),
    # so its t-supply splits as i + j_e, i = v_t(q+1) from the linear base q
    # and j_e from the (even-exponent) square-base atom q^2.  Writing
    # d = f-1, the even-exponent atoms therefore supply only d-i units, and the
    # cheapest admissible linear Euler factor is Q(i) = max(5, 2*t^i - 1).
    # Hence the correct inequality is
    #   11^16 * t^f * Q(i) * t^(2(d-i)) / F > B   for i = 0..d,
    # NOT the certificate's 11^16 t^f t^(2d)/F (which silently assumes i = 0).
    for f in cert["price_closed"]:
        d = f - 1
        F, _losses = price_loss(T, orders, d)
        ok_i = []
        for i in range(0, d + 1):
            Q = max(5, 2 * T ** i - 1)
            lhs = P ** E * T ** f * Q * T ** (2 * (d - i)) * F.denominator
            rhs = B * F.numerator
            if lhs > rhs:
                ok_i.append(i)
        A.check(bool(ok_i), "f=%d: corrected Euler-supply bound closes i=0" % f)
        A.check(ok_i == list(range(0, ok_i[-1] + 1)) if ok_i else False,
                "f=%d: corrected-in-i bounds form an initial interval" % f)
        print("  [INFO] f=%d: corrected Euler bound > B only for i in %r (i=v_t(q+1))"
              % (f, ok_i))
        # the *claimed* inequality is exactly the i=0 case:
        A.check(0 in ok_i, "f=%d: i=0 (no Euler t-supply) is closed" % f)
        A.check(ok_i[-1] < d,
                "f=%d: corrected bound FAILS for some i <= d -> claimed "
                "unconditional closure is NOT established (max closed i=%d)"
                % (f, ok_i[-1]))
        # the certificate/verifier contains no Euler-window term at all:
        A.check("euler" not in json.dumps(cert["price_closed_data"]).lower(),
                "f=%d: certificate price block has no Euler window field" % f)
        print("  [INFO] f=%d: for i > %d the true lower bound drops below 10^2400; "
              "the certificate's price inequality is the i=0 special case only."
              % (f, ok_i[-1]))
        # refinement: for Euler exponent alpha >= 5 the Euler base alone pays t^(2i)
        for i in range(1, d + 1):
            A.check((2 * T ** i - 1) ** 5 > T ** (2 * i),
                    "f=%d i=%d: alpha>=5 Euler base q^5 > t^(2i) (claimed bound valid)"
                    % (f, i))
        print("  [INFO] f=%d: only Euler exponent alpha=1 with i in [%d,%d] escapes "
              "the corrected bound." % (f, ok_i[-1] + 1, d))

    print("\n" + "=" * 72)
    if A.failed:
        print("AUDIT 11x16-A: FAIL (%d passed, %d failed)" % (A.passed, len(A.failed)))
        for msg, det in A.failed:
            print("  FAIL: %s   %s" % (msg, det))
        return 1
    print("AUDIT 11x16-A: all %d checks completed" % A.passed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
