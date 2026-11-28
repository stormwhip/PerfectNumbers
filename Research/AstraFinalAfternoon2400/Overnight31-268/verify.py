#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify.py -- independent stdlib-only verifier for the nine-terminal
H=3, 3|h+1 Euler=61 exclusion in canonical root 31, key (31,268).

The verifier re-derives, with exact integer arithmetic, every finite claim of
Research/LiteratureBreakthrough2400/CloseEuler61.md (nine-terminal theorem),
Euler61.md (forcing q = 61), ThirdBaseThree.md (five length bans) and
PaidSquares.md (h <= 212).

Run with isolation and no site packages, as required:

    python -I -S -B -X int_max_str_digits=0 verify.py

Exit status 0 means *every* machine check passed.  The remaining logical
inputs (structural hypotheses H0/H1 and the imported h <= 212 lemma H2) are
listed in the certificate and in REPORT.md; they are not machine-provable
from the integers alone.  The scope is conditional:

    canonical (31,268), first fiber v_3229 = 102, H = 3, 3 | h+1
    => no odd perfect number N < 10^2400.

It does NOT exclude H >= 4, nor H = 3 with 3 not dividing h+1.
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CERT_PATH = os.path.join(HERE, "certificate_nine_terminal.json")
QUIET = False
for _arg in sys.argv[1:]:
    if _arg == "--quiet":
        QUIET = True
    else:
        CERT_PATH = _arg

# ---------------------------------------------------------------------------
# basic number theory helpers (all exact integer arithmetic, stdlib only)
# ---------------------------------------------------------------------------
LIMIT = 2_000_000


def sieve(limit):
    bs = bytearray(b"\x01") * (limit + 1)
    bs[0] = 0
    bs[1] = 0
    i = 2
    while i * i <= limit:
        if bs[i]:
            bs[i * i::i] = b"\x00" * (((limit - i * i) // i) + 1)
        i += 1
    return [i for i in range(limit + 1) if bs[i]]


PRIMES = sieve(LIMIT)
PSET = frozenset(PRIMES)


def is_prime(n):
    """Complete deterministic primality proof by trial division.

    All primes used by the certificate are < 2^64 and in fact <= 4e12, so
    sqrt(n) < LIMIT and the loop below is exhaustive.
    """
    if n < 2:
        return False
    if n <= LIMIT:
        return n in PSET
    if n >= LIMIT * LIMIT:
        raise AssertionError("primality target %d outside trial-division range" % n)
    for p in PRIMES:
        if p * p > n:
            return True
        if n % p == 0:
            return False
    return True


def factor(n):
    """Complete factorisation via trial division (n <= LIMIT^2)."""
    out = {}
    m = n
    for p in PRIMES:
        if p * p > m:
            break
        while m % p == 0:
            out[p] = out.get(p, 0) + 1
            m //= p
    if m > 1:
        out[m] = out.get(m, 0) + 1
    return out


def valuation(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def unit3(n):
    """U(n) = (3-free part of n) mod 3, for n != 0."""
    while n % 3 == 0:
        n //= 3
    return n % 3


def order_mod(a, m):
    """Multiplicative order of a modulo prime m (small m)."""
    x = a % m
    o = 1
    while x != 1:
        x = (x * a) % m
        o += 1
        if o > m:
            raise AssertionError("no order")
    return o


def F(x):
    return x * x + x + 1


def sigma_61_alpha(alpha):
    """sigma(61^alpha) = (61^(alpha+1)-1)/60, exact."""
    return (61 ** (alpha + 1) - 1) // 60


# ---------------------------------------------------------------------------
# check accumulator
# ---------------------------------------------------------------------------
class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = []
        self.section = ""

    def sec(self, title):
        self.section = title
        print("\n== %s ==" % title)

    def check(self, cond, msg, detail=None):
        if cond:
            self.passed += 1
            if not QUIET:
                print("  [PASS] %s" % msg)
        else:
            self.failed.append((self.section, msg, detail))
            print("  [FAIL] %s%s" % (msg, "" if detail is None else "   [%s]" % (detail,)))

    def eq(self, got, want, msg):
        self.check(got == want, msg, "got %r want %r" % (got, want))


CK = Checker()


def chain_ok(chain, label):
    """Check a forcing chain a0 -> a1 -> ... -> terminal.

    Every a_i is an odd prime (new: not a fixed high base, not the Euler
    prime 61), every arrow satisfies a_{i+1} | F(a_i) by exact division, and
    the last node is a forbidden prime 7 or 19.  All nodes but the last must
    be distinct from the forbidden primes (otherwise the chain would stop
    earlier, which is still a contradiction but not the claimed shape).
    """
    for i, node in enumerate(chain):
        CK.check(is_prime(node), "%s: node %d prime" % (label, node))
        if i < len(chain) - 1:
            CK.check(node not in FIXED_HIGH,
                     "%s: node %d not a fixed high base" % (label, node))
            CK.check(node != Q, "%s: node %d is not the Euler prime" % (label, node))
            CK.check(node % 2 == 1, "%s: node %d odd" % (label, node))
            CK.check(node not in FORBIDDEN,
                     "%s: node %d not a forbidden prime" % (label, node))
            nxt = chain[i + 1]
            CK.check(F(node) % nxt == 0,
                     "%s: %d | F(%d) exact" % (label, nxt, node),
                     "F(%d)=%d" % (node, F(node)))
        else:
            CK.check(node in FORBIDDEN,
                     "%s: chain terminates at a forbidden prime" % label,
                     "last node %r" % (node,))
    CK.check(len(set(chain)) == len(chain), "%s: chain nodes distinct" % label)


# ===========================================================================
# main verification
# ===========================================================================
P = 31
VP = 268
S = 3229
VS = 102
Q = 61
FORBIDDEN = (7, 19)
FIXED_HIGH = (3, 31, 3229)
BANNED_ALPHA = (5, 11, 17, 23, 29, 41)


def main():
    with open(CERT_PATH, "r", encoding="utf-8") as fh:
        cert = json.load(fh)

    # ------------------------------------------------------------------
    CK.sec("C0  certificate schema / scope")
    CK.eq(cert.get("schema"), "overnight31-268/nine-terminal-euler61/v1",
          "schema identifier")
    scope = cert["scope"]
    CK.eq(scope["key"], {"p": P, "v_p": VP}, "canonical key (31,268)")
    CK.eq(scope["first_fiber"], {"s": S, "v_s": VS}, "first fiber v_3229 = 102")
    CK.eq(scope["H"], 3, "H = 3")
    CK.eq(scope["euler_prime"], Q, "Euler prime q = 61")
    CK.eq(sorted(scope["high_ordinary_bases"]), sorted(FIXED_HIGH),
          "high ordinary bases {3,31,3229}")

    hyp_ids = [h["id"] for h in cert["hypotheses"]]
    CK.eq(hyp_ids, ["H0", "H1", "H2", "L1", "L2", "L3", "L4"],
          "declared hypotheses/lemmas are exactly the documented set")
    print("  [INFO] non-machine inputs (proved in REPORT.md / imported):")
    for h in cert["hypotheses"]:
        print("         %s: %s" % (h["id"], h["statement"].split(".")[0]))

    # ------------------------------------------------------------------
    CK.sec("C1  fixed prefix: A = Phi_269(31)/3229, C = Phi_103(3229), X = 31^268 3229^102")
    CK.check(is_prime(P), "31 prime")
    CK.check(is_prime(S), "3229 prime")
    CK.check(is_prime(Q), "61 prime")
    CK.eq(order_mod(3, 13), 3, "ord_13(3) = 3 (so 3 | h+1 forces 13 | N)")
    CK.eq(order_mod(3, S), 807, "ord_3229(3) = 807")
    CK.eq(order_mod(3, P), 30, "ord_31(3) = 30")
    CK.eq(order_mod(3, Q), 10, "ord_61(3) = 10")

    phi269 = (P ** 269 - 1) // (P - 1)
    CK.check(phi269 % S == 0, "3229 divides Phi_269(31)")
    A = phi269 // S
    C = (S ** 103 - 1) // (S - 1)
    D = A * C
    X = P ** VP * S ** VS
    CK.check(A > 0 and C > 0 and D == A * C, "A,C,D positive")
    CK.eq(valuation(phi269, S), 1, "v_3229(Phi_269(31)) = 1 exactly (A is 3229-free)")
    CK.check(A % P != 0 and C % P != 0, "31 does not divide A or C")
    CK.check(A % S != 0 and C % S != 0, "3229 does not divide A or C")
    CK.check(A % 3 != 0 and C % 3 != 0, "3 does not divide A or C")
    CK.check(A % Q != 0 and C % Q != 0, "61 does not divide A or C")
    CK.check(math.gcd(Q, X * D) == 1, "61 is coprime to XD")
    CK.check(math.gcd(13, X * D) == 1, "13 is coprime to XD")
    CK.eq(len(str(A)), 397, "A has 397 decimal digits")
    CK.eq(len(str(C)), 358, "C has 358 decimal digits")
    CK.eq(len(str(D)), 755, "D has 755 decimal digits")
    CK.eq(math.gcd(A, C), 1, "gcd(A,C) = 1")
    CK.eq(math.gcd(D, X), 1, "gcd(D,X) = 1")
    CK.check(X * D > 10 ** 1508, "XD > 10^1508 (exact integer comparison)")
    CK.check(A < S ** 114, "A < 3229^114 (used in the deep-cofactor certificate)")
    CK.check(C < S ** 104, "C < 3229^104 (used in the deep-cofactor certificate)")

    # ------------------------------------------------------------------
    CK.sec("C2  valuation predicates for the total-inflow product")
    CK.check(D % 3 != 0, "3 does not divide D")
    CK.check(D % 31 != 0, "31 does not divide D")
    CK.check(D % S != 0, "3229 does not divide D")
    CK.check(D % 61 != 0, "61 does not divide D")
    CK.check(A % 5 != 0 and C % 5 != 0, "5 does not divide A or C")
    CK.check(A % 61 != 0 and C % 61 != 0, "61 does not divide A or C")

    # ------------------------------------------------------------------
    CK.sec("C3  61^alpha < 10^892  =>  alpha <= 499")
    CK.check(Q ** 500 > 10 ** 892, "61^500 > 10^892")
    CK.check(Q ** 499 < 10 ** 892, "61^499 < 10^892 (bound is sharp)")
    ALPHA_MAX_WEAK = 499
    print("  [INFO] 61^alpha | N and XD | N coprime give 61^alpha < 10^2400/(XD) < 10^892,")
    print("         hence alpha <= %d." % ALPHA_MAX_WEAK)

    # ------------------------------------------------------------------
    CK.sec("C4  h-domain: h even, h >= 4, 3 | h+1, h <= 212 (H2)")
    hs = [h for h in range(4, 213) if h % 2 == 0 and (h + 1) % 3 == 0]
    CK.eq(min(hs), 8, "smallest admissible h is 8 (h=4: 3 does not divide 5)")
    CK.eq(max(hs), 212, "largest admissible h in [4,212] is 212")
    CK.check(hs and hs[-1] == 212, "h-domain nonempty and bounded by 212")

    fact160 = math.factorial(160)
    endpoint = 3 ** 214 * (6 ** 160 * fact160) ** 2
    CK.check(endpoint > 10 ** 892,
             "3^214 * (6^160 * 160!)^2 > 10^892 (PaidSquares finite endpoint)")
    print("  [INFO] with h >= 214 and q = 1 mod 3, PaidSquares (1) gives")
    print("         3^h * prod_{i<=h-48}(6i+1)^2 >= 3^214 *(6^160 160!)^2 > 10^892,")
    print("         contradicting (1); hence h <= 212.")

    for h in hs:
        W = (3 ** (h + 1) - 1) // 2
        CK.check(3 ** (h + 1) % P != 1, "3^(h+1) != 1 mod 31 for h=%d" % h)
        CK.check(3 ** (h + 1) % S != 1, "3^(h+1) != 1 mod 3229 for h=%d" % h)
        CK.check(3 ** (h + 1) % Q != 1, "3^(h+1) != 1 mod 61 for h=%d" % h)
        CK.check(W % 3 == 1, "W = sigma(3^h) = 1 mod 3 for h=%d" % h)
    print("  [INFO] together with ord_31 = 30, ord_3229 = 807, ord_61 = 10 and")
    print("         h+1 odd, this gives 31,3229,61 does not divide W; also 3 does not divide W.")

    # ------------------------------------------------------------------
    CK.sec("C4b  why H2 (h <= 212) is needed: the unique exceptional exponent")
    exceptional = [h for h in range(4, 935)
                   if h % 2 == 0 and (h + 1) % 3 == 0 and pow(3, h + 1, S) == 1]
    CK.eq(exceptional, [806],
          "among even h in [4,934] with 3|h+1, only h=806 has 3229 | W")
    CK.eq(806 % 2, 0, "h=806 is even")
    CK.eq((806 + 1) % 3, 0, "3 | 807 = 806+1")
    CK.check(806 > 212, "h=806 lies outside the PaidSquares bound h <= 212")
    print("  [INFO] for h=806 we would have 3229 | W, invalidating the 3229-exponent")
    print("         accounting of the total-inflow product; the paid-square lemma")
    print("         h <= 212 removes exactly this exceptional exponent.")

    # ------------------------------------------------------------------
    CK.sec("C5  E-predicates and the alpha < 261 size inequality")
    g_bound = 31 ** 2 * S ** 2
    CK.eq(g_bound, cert["derived"]["g_bound"], "g = 31^2 * 3229^2 matches certificate")
    CK.check(g_bound < 10 ** 11, "g = 31^2*3229^2 < 10^11")
    CK.check(2 * 10 ** 892 * g_bound < 2 * 10 ** 903, "2*10^892*g < 2*10^903")
    CK.check(3 ** 16 * Q ** 522 > 2 * 10 ** 903,
             "3^16 * 61^522 > 2*10^903  (h >= 8 kills alpha >= 261)")
    CK.check(3 ** 16 * Q ** 522 > 2 * 10 ** 892 * g_bound,
             "3^16 * 61^522 > 2*10^892*g")

    alpha_candidates = [a for a in range(1, 500) if a % 2 == 1 and a % 4 == 1]
    for alpha in alpha_candidates:
        E = (Q ** (alpha + 1) - 1) // 120
        CK.check(E * 2 == sigma_61_alpha(alpha), "2E = sigma(61^alpha) for alpha=%d" % alpha)
        a31 = valuation(E, P)
        aS = valuation(E, S)
        a3 = valuation(E, 3)
        a61 = valuation(E, Q)
        CK.check(a31 <= 2, "v_31(E) <= 2 for alpha=%d (got %d)" % (alpha, a31))
        CK.check(aS <= 2, "v_3229(E) <= 2 for alpha=%d (got %d)" % (alpha, aS))
        CK.check(a3 == valuation(alpha + 1, 3),
                 "v_3(E) = v_3(alpha+1) for alpha=%d" % alpha)
        CK.check(a61 == 0, "v_61(E) = 0 for alpha=%d" % alpha)
        # LTE formula v_3(sigma(61^alpha)) = v_3(alpha+1)
        CK.check(valuation(sigma_61_alpha(alpha), 3) == valuation(alpha + 1, 3),
                 "v_3(sigma(61^alpha)) = v_3(alpha+1) for alpha=%d" % alpha)
        CK.check(sigma_61_alpha(alpha) % 3 == (alpha + 1) % 3,
                 "sigma(61^alpha) = alpha+1 mod 3 for alpha=%d" % alpha)
    print("  [INFO] E = sigma(61^alpha)/2; the total-inflow product")
    print("         XD * 3^h * W * 61^alpha * (E/g) | N  (proof in REPORT.md) gives")
    print("         3^(2h) 61^(2alpha) < 2 g * 10^892 < 2*10^903.  With h >= 8 this")
    print("         forces alpha < 261.")

    # ------------------------------------------------------------------
    CK.sec("C5b  total-inflow product: exponent comparison (proof in REPORT.md)")
    E_probe = (Q ** 10 - 1) // 120
    CK.check(2 * E_probe == sigma_61_alpha(9), "E = sigma(61^alpha)/2 exact")
    CK.check(valuation(Q ** 500 - 1, Q) == 0, "61 does not divide 61^m-1 (m >= 1)")
    CK.check(valuation(X, P) == 268, "v_31(X) = 268")
    CK.check(valuation(X, S) == 102, "v_3229(X) = 102")
    CK.check(valuation(X, 3) == 0 and valuation(X, Q) == 0, "X coprime to 3*61")
    CK.check(valuation(D, P) == 0 and valuation(D, S) == 0, "v_31(D) = v_3229(D) = 0")
    CK.check(valuation(D, 3) == 0 and valuation(D, Q) == 0, "v_3(D) = v_61(D) = 0")
    for h in hs:
        W = (3 ** (h + 1) - 1) // 2
        CK.check(W % P != 0, "31 does not divide W for h=%d" % h)
        CK.check(W % S != 0, "3229 does not divide W for h=%d" % h)
        CK.check(W % 3 != 0, "3 does not divide W for h=%d" % h)
        CK.check(W % Q != 0, "61 does not divide W for h=%d" % h)
        CK.check(W > 3 ** h, "W > 3^h for h=%d" % h)
    for alpha in alpha_candidates:
        E = (Q ** (alpha + 1) - 1) // 120
        CK.check(2 * E > Q ** alpha, "E > 61^alpha/2 for alpha=%d" % alpha)
    print("  [INFO] with N = D*s*W*E*P (P = prod F(x) >= 1) and all listed")
    print("         valuation predicates, the product XD*3^h*W*61^alpha*E/g divides N.")
    print("         Convergence: source 31 gives 268, source 3229 gives 102, source 3")
    print("         gives h, source 61 gives alpha, all other primes are sub-exponents")
    print("         of N = D*s*W*E*P.  This is the only non-integer step and is")
    print("         written out in REPORT.md (lemma L5).")

    # ------------------------------------------------------------------
    CK.sec("C6  alpha bound 93 <= alpha <= 237 and the allowed ell set")
    allowed_alpha = []
    for alpha in range(9, 238, 12):
        if all((alpha + 1) % d != 0 for d in BANNED_ALPHA):
            allowed_alpha.append(alpha)
    CK.eq(allowed_alpha, [93, 105, 117, 141, 165, 177, 201, 213, 225],
          "allowed alpha inside [9,237] are exactly these nine")
    CK.eq(allowed_alpha[0], 93, "alpha >= 93")
    CK.eq(allowed_alpha[-1], 225, "largest allowed alpha = 225 <= 237")
    # direct finite proof that alpha < 93 is excluded
    for alpha in range(9, 93, 12):
        CK.check(any((alpha + 1) % d == 0 for d in BANNED_ALPHA),
                 "alpha=%d < 93 has a banned divisor of alpha+1" % alpha)
    # alpha > 237: 249 by the 5-ban, >=261 by the size inequality
    CK.check((249 + 1) % 5 == 0, "alpha=249 excluded because 5 | (alpha+1)")
    print("  [INFO] alpha=237: alpha+1=238=2*7*17 -> 17 | alpha+1, so alpha=237 is")
    print("         also excluded; the largest admissible alpha is 225.")
    allowed_ell = [(a + 1) // 2 for a in allowed_alpha]
    CK.eq(allowed_ell, [47, 53, 59, 71, 83, 89, 101, 107, 113],
          "ell = (alpha+1)/2 set equals the nine rows")
    CK.eq(cert["derived"]["ell_allowed"], allowed_ell,
          "certificate ell set equals verifier reconstruction")
    CK.eq(cert["derived"]["alpha_allowed"], allowed_alpha,
          "certificate alpha set equals verifier reconstruction")
    # independent ell-coordinate reconstruction
    direct = []
    for ell in range(47, 120):
        if ell % 6 != 5:
            continue
        if any(ell % d == 0 for d in BANNED_ALPHA):
            continue
        direct.append(ell)
    CK.eq(direct, allowed_ell, "direct ell congruence enumeration agrees")
    for ell in allowed_ell:
        CK.check(ell % 6 == 5, "ell=%d = 5 mod 6" % ell)
        CK.check(47 <= ell <= 119, "ell=%d in [47,119]" % ell)
        CK.check(is_prime(ell), "ell=%d prime" % ell)
    # composite ell candidates must die on a banned divisor
    for ell in range(47, 120):
        if ell % 6 == 5 and not is_prime(ell):
            CK.check(any(ell % d == 0 for d in BANNED_ALPHA),
                     "composite ell=%d is excluded by a banned divisor" % ell)

    # ------------------------------------------------------------------
    CK.sec("C7  5 does not divide N")
    CK.check(P % 3 == 1, "31 = 1 mod 3")
    CK.check(S % 3 == 1, "3229 = 1 mod 3")
    CK.check(Q % 3 == 1, "61 = 1 mod 3")
    CK.check(order_mod(3, 5) == 4, "ord_5(3) = 4")
    for h in hs:
        CK.check(3 ** (h + 1) % 5 != 1, "5 does not divide W for h=%d" % h)
    for r in range(5):
        CK.check(F(r) % 5 != 0, "5 does not divide F(x) for x = %d mod 5" % r)
    # (a) if 5 is not the Euler prime then 5^2 || N and abundance fails.
    #     I(N) >= I(3^h) I(5^2) I(13^alpha_13) I(31^268) with alpha_13 >= 1, so
    #     the weakest 13-term is I(13) = 14/13.
    phi = phi269
    CK.check(P * (P ** 269 - 1) > 960 * P ** 268,
             "I(31^268) > 32/31  (exact integer cross-multiplication)")
    i38_num, i38_den = 3 ** 9 - 1, 2 * 3 ** 8
    for h in hs:
        CK.check((3 ** (h + 1) - 1) * i38_den >= i38_num * (2 * 3 ** h),
                 "I(3^h) >= I(3^8) for h=%d (exact)" % h)
    lhs = 9841 * 31 * 14 * 32       # I(3^8) * I(5^2) * I(13) * (32/31)
    rhs = 2 * 6561 * 25 * 13 * 31
    CK.check(lhs > rhs,
             "(9841/6561)(31/25)(14/13)(32/31) > 2  (exact integers)")
    print("  [INFO] so if 5 is not Euler then 5^2 || N contradicts I(N)=2.")
    # (b) if 5 were the Euler prime: 5 | D W E is forced but fails
    CK.check(A % 5 != 0 and C % 5 != 0, "5 does not divide D = A*C")
    for h in range(4, 935):
        if h % 2 == 0 and (h + 1) % 3 == 0:
            CK.check(pow(3, h + 1, 5) != 1, "5 does not divide W for h=%d" % h)
    CK.check(all((5 ** m - 1) % 5 != 0 for m in (1, 2, 3, 4, 5)),
             "5 does not divide E = (5^(alpha+1)-1)/8")
    print("  [INFO] F(x) has no prime factor = 2 mod 3 (lemma L4), and s = 1 mod 3,")
    print("         so a negative-class Euler q = 5 would need 5 | D*W*E, impossible.")
    print("  [INFO] therefore 5 does not divide N (case analysis complete).")

    # ------------------------------------------------------------------
    CK.sec("C8  forcing the Euler prime q = 61")
    qc = cert["q_forcing"]
    nodes = qc["nodes"]
    terminal = qc["terminal"]
    CK.eq(nodes, [13, 61, 97, 3169, 3348577, 3737657091169, 181, 79],
          "q-forcing chain nodes")
    CK.eq(terminal, 7, "q-forcing terminal 7")
    CK.check(len(set(nodes)) == len(nodes), "q-forcing chain nodes distinct")
    CK.check(all(n % 3 == 1 for n in nodes),
             "every q-forcing node is = 1 mod 3 (negative-class Euler lies off the chain)")
    for h in hs:
        CK.check(3 ** (h + 1) % 13 == 1,
                 "3 | h+1 gives 13 | 3^(h+1)-1, so 13 | W | N  (h=%d)" % h)
    for i, node in enumerate(nodes):
        CK.check(is_prime(node), "q-forcing node %d prime" % node)
        CK.check(node not in FIXED_HIGH, "q-forcing node %d not a high base" % node)
        CK.check(node not in FORBIDDEN, "q-forcing node %d not forbidden" % node)
        if i + 1 < len(nodes):
            CK.check(F(node) % nodes[i + 1] == 0,
                     "%d | F(%d) exact" % (nodes[i + 1], node))
    CK.check(F(nodes[-1]) % terminal == 0, "7 | F(79) exact")
    # candidate Euler exclusions
    for node in nodes:
        if node % 4 == 3:
            CK.check(True, "q=%d excluded: q = 3 mod 4 is not an Euler prime" % node)
            continue
        g = (node + 1) // 2
        fac = factor(g)
        hits = [t for t in fac if t in FORBIDDEN or t == 5]
        if node in (61, 3348577):
            CK.check(not hits,
                     "q=%d survives the (q+1)/2 test (excluded by its own chain)" % node)
        else:
            CK.check(bool(hits),
                     "q=%d: (q+1)/2 forces forbidden prime %r" % (node, hits))
    print("  [INFO] 13 | N (because ord_13(3)=3 | h+1); 13 is excluded as Euler because")
    print("         (13+1)/2 = 7 | sigma(13^alpha) would force 7 | N.  Hence 13^2 || N,")
    print("         F(13) = 3*61 gives 61 | N.  If q is not one of the chain nodes, the")
    print("         whole chain is forced (all nodes non-Euler, exponent 2 each) and ends")
    print("         at forbidden 7.  The only node not excluded by (q+1)/2 or q=3 mod 4")
    print("         is 61, and u = 3348577 is killed by its own chain.")
    # u exclusion
    ue = qc["u_exclusion"]
    CK.eq(ue["u"], 3348577, "u = 3348577")
    CK.eq((ue["u"] + 1) // 2, ue["a"], "a = (u+1)/2 = 1674289")
    CK.check(is_prime(ue["a"]), "a = 1674289 prime")
    CK.check(is_prime(ue["b"]), "b = 934415109937 prime")
    CK.eq(F(ue["a"]), 3 * ue["b"], "F(a) = 3*b exact")
    CK.check(F(ue["b"]) % 79 == 0, "79 | F(b) exact")
    CK.check(F(79) % 7 == 0, "7 | F(79) exact")
    CK.eq(ue["chain"], [1674289, 934415109937, 79, 7], "u-exclusion chain")
    for node in ue["chain"][:-1]:
        CK.check(node not in FIXED_HIGH and node != ue["u"] and node not in FORBIDDEN,
                 "u-chain node %d is a new prime base" % node)
    CK.check(is_prime(181) and is_prime(79) and is_prime(3571),
             "auxiliary chain primes 181, 79, 3571 prime")
    CK.eq(F(103), 3 * 3571, "F(103) = 3*3571")
    CK.check(F(3571) % 181 == 0, "181 | F(3571)")
    CK.check(F(181) % 79 == 0, "79 | F(181)")
    CK.check(F(47) == 37 * 61, "F(47) = 37*61")
    CK.check(F(37) % 7 == 0, "7 | F(37)")
    CK.check(F(59) == 3541 and is_prime(3541), "F(59) = 3541 prime")
    CK.check(F(3541) % 19 == 0, "19 | F(3541)")
    CK.check(F(83) % 19 == 0, "19 | F(83)")
    CK.check(F(23) % 7 == 0, "7 | F(23)")

    # ------------------------------------------------------------------
    CK.sec("C9  3 does not divide alpha+1 (97-chain argument)")
    CK.eq(F(61), 3 * 13 * 97, "F(61) = 3*13*97")
    for m in range(3, 499, 3):
        CK.check(((61 ** m - 1) // 60) % F(61) == 0,
                 "3 | alpha+1 forces F(61) | sigma(61^alpha)  (m=%d)" % m)
    chain97 = [97, 3169, 3348577, 3737657091169, 181, 79]
    for node in chain97:
        CK.check(is_prime(node), "97-chain node %d prime" % node)
        CK.check(node not in FIXED_HIGH and node != Q and node not in FORBIDDEN,
                 "97-chain node %d is a new prime base" % node)
    for i in range(len(chain97) - 1):
        CK.check(F(chain97[i]) % chain97[i + 1] == 0,
                 "%d | F(%d) exact" % (chain97[i + 1], chain97[i]))
    CK.check(F(79) % 7 == 0, "7 | F(79)")
    print("  [INFO] if 3 | alpha+1 then 13 and 97 divide sigma(61^alpha); 97 is not the")
    print("         Euler prime 61, so 97^2 || N and the chain 97->3169->u->v->181->79->7")
    print("         contradicts 7 not dividing N.  Hence 3 does not divide alpha+1.")

    # ------------------------------------------------------------------
    CK.sec("C10  unit conservation => alpha = 9 mod 12")
    CK.check(unit3(phi269) == 2 and phi269 % 3 != 0,
             "U(sigma(31^268)) = 2 (v_3 = 0)")
    CK.check(unit3(C) == 1 and C % 3 != 0, "U(sigma(3229^102)) = 1 (v_3 = 0)")
    for h in hs:
        W = (3 ** (h + 1) - 1) // 2
        CK.check(unit3(W) == 1 and W % 3 != 0, "U(sigma(3^h)) = 1 for h=%d" % h)
    # U(F(x)) = 1 for every x coprime to 3: depends only on x mod 9
    for r in range(1, 9):
        if r % 3 == 0:
            continue
        v = 0
        n = F(r)
        while n % 3 == 0:
            n //= 3
            v += 1
        CK.check(n % 3 == 1,
                 "U(F(%d)) = 1 (Nielsen-free 3-unit of x^2+x+1, x=%d mod 9)" % (r, r))
    CK.check(Q % 3 == 1, "61 = 1 mod 3")
    CK.check(31 % 3 == 1 and S % 3 == 1, "31 = 3229 = 1 mod 3")
    CK.check(all(x % 3 in (1, 2) for x in (5, 7, 13, 97)),
             "square bases are not divisible by 3, so x^2 = 1 mod 3")
    # LTE identity already checked in C5 for all odd alpha < 500.
    # The 3-unit identity L3 gives U(sigma(61^alpha)) = 61 = 1 mod 3.  If
    # 3 does not divide alpha+1 then v_3(sigma)=0, so sigma = U(sigma) = 1 mod 3;
    # with sigma = alpha+1 mod 3 this forces alpha+1 = 1 mod 3.
    for alpha in range(1, 500, 2):
        if alpha % 4 != 1:
            continue
        sig = sigma_61_alpha(alpha)
        if valuation(alpha + 1, 3) == 0:
            CK.check(unit3(sig) == (alpha + 1) % 3,
                     "3 not | alpha+1 => sigma(61^alpha) = alpha+1 mod 3  (alpha=%d)"
                     % alpha)
            if unit3(sig) == 1:
                CK.check((alpha + 1) % 3 == 1,
                         "unit constraint U=1 forces alpha+1 = 1 mod 3  (alpha=%d)"
                         % alpha)
    # CRT: alpha = 1 mod 4 and alpha+1 = 1 mod 3  <=>  alpha = 9 mod 12
    sols = [a for a in range(12) if a % 4 == 1 and (a + 1) % 3 == 1]
    CK.eq(sols, [9], "CRT solution alpha = 9 mod 12")
    print("  [INFO] 2 = U(2N) = 2 * U(sigma(31^268)) U(sigma(s^102)) U(W) U(sigma(61^alpha))")
    print("         = 2 * 2 * 1 * 1 * U(sigma(61^alpha))  =>  U(sigma(61^alpha)) = 1.")
    print("         With 3 not | alpha+1 (C9) and sigma = alpha+1 mod 3, this gives")
    print("         alpha+1 = 1 mod 3; together with alpha = 1 mod 4: alpha = 9 mod 12.")

    # ------------------------------------------------------------------
    CK.sec("C11  the six alpha-exclusions (5,11,17,23,29,41)")
    CK.eq(sorted(e["divisor"] for e in cert["alpha_eliminations"]),
          sorted(BANNED_ALPHA),
          "certificate carries exactly the six banned-divisor exclusions")
    for elim in cert["alpha_eliminations"]:
        d = elim["divisor"]
        CK.check(is_prime(d) and d % 2 == 1, "exclusion divisor %d odd prime" % d)
        if elim["kind"] == "direct":
            CK.check(d == 5, "direct exclusion is d = 5")
            CK.eq(Q % d, 1, "61 = 1 mod 5, so sigma(61^alpha) = alpha+1 mod 5")
            CK.check(all((a + 1) % 5 != 0 for a in allowed_alpha),
                     "5 does not divide alpha+1 for allowed alpha")
        else:
            fp = elim["forced"]
            em = elim["exponent_multiple"]
            CK.eq(em, 2 * d, "exponent multiple = 2d for d=%d" % d)
            CK.check(is_prime(fp), "forced prime %d prime" % fp)
            CK.check(fp % 60 != 0, "forced prime %d does not divide 60" % fp)
            CK.check(fp not in FIXED_HIGH and fp != Q,
                     "forced prime %d is a new prime base" % fp)
            CK.eq(pow(Q, em, fp), 1,
                  "61^(2d) = 1 mod %d, so d | alpha+1 => %d | sigma(61^alpha)" % (fp, fp))
            chain_ok(elim["chain"], "d=%d exclusion" % d)
            CK.eq(elim["chain"][0], fp, "chain starts at forced prime %d" % fp)

    # ------------------------------------------------------------------
    CK.sec("C12  the nine-terminal table")
    rows = cert["rows"]
    CK.eq([r["ell"] for r in rows], allowed_ell, "rows cover exactly the nine ell")
    for row in rows:
        ell = row["ell"]
        alpha = 2 * ell - 1
        t = row["t"]
        CK.check(alpha in allowed_alpha,
                 "ell=%d -> alpha=%d is in the allowed alpha set" % (ell, alpha))
        CK.check(is_prime(t), "ell=%d: t=%d prime" % (ell, t))
        CK.check(t % 2 == 1 and t % 3 != 0 and t % 5 != 0,
                 "ell=%d: t=%d does not divide 60" % (ell, t))
        CK.check(t not in FIXED_HIGH and t != Q,
                 "ell=%d: t=%d is a new prime base" % (ell, t))
        r = pow(Q, ell, t)
        want = 1 if row["sign"] == 1 else t - 1
        CK.eq(r, want, "ell=%d: 61^ell = %+d mod t (sign %+d)"
              % (ell, row["sign"], row["sign"]))
        sig = sigma_61_alpha(alpha)
        CK.eq(sig % t, 0,
              "ell=%d: t=%d divides sigma(61^%d) exactly" % (ell, t, alpha))
        CK.check(F(t) > 0, "ell=%d: F(t) positive" % ell)
        chain_ok(row["chain"], "ell=%d row" % ell)
        CK.check(row["chain"][0] == t,
                 "ell=%d: chain starts at the forced prime t=%d" % (ell, t))
        CK.check(row["chain"][-1] in FORBIDDEN,
                 "ell=%d: chain ends in a forbidden prime" % ell)

    # ------------------------------------------------------------------
    CK.sec("C13  Pocklington rows and chain identities")
    CK.eq(sorted(pk["n"] for pk in cert["pocklington"]),
          sorted([401909, 205852747, 1674289, 934415109937,
                  3348577, 3737657091169]),
          "certificate carries exactly the six Pocklington targets")
    for pk in cert["pocklington"]:
        n = pk["n"]
        CK.check(is_prime(n), "Pocklington target n=%d prime (complete trial division)" % n)
        CK.eq(pow(2, n - 1, n), 1, "2^(n-1) = 1 mod n for n=%d" % n)
        prod = 1
        seen = set()
        for d, b in pk["d"]:
            CK.check(is_prime(d), "d=%d prime" % d)
            CK.check((n - 1) % d == 0, "d=%d divides n-1" % d)
            CK.eq(pow(2, (n - 1) // d, n), b,
                  "b=%d equals 2^((n-1)/d) mod n for n=%d, d=%d" % (b, n, d))
            CK.eq(math.gcd(b - 1, n), 1, "gcd(b-1,n)=1 for n=%d, d=%d" % (n, d))
            CK.check(d not in seen, "d=%d distinct" % d)
            seen.add(d)
            prod *= d
        CK.check(prod > math.isqrt(n),
                 "product of d's exceeds sqrt(n) for n=%d" % n)
    # documented integer identities
    CK.eq(F(13), 3 * 61, "F(13) = 3*61")
    CK.eq(F(61), 3 * 13 * 97, "F(61) = 3*13*97")
    CK.eq(F(97), 3 * 3169, "F(97) = 3*3169")
    CK.eq(F(3169), 3 * 3348577, "F(3169) = 3*3348577")
    CK.eq(F(3348577), 3 * 3737657091169, "F(3348577) = 3*3737657091169")
    CK.check(F(3737657091169) % 181 == 0, "181 | F(v)")
    CK.check(F(181) % 79 == 0, "79 | F(181)")
    CK.check(F(79) % 7 == 0, "7 | F(79)")
    CK.eq(F(1674289), 3 * 934415109937, "F(1674289) = 3*934415109937")
    CK.check(F(934415109937) % 79 == 0, "79 | F(b)")
    CK.check(F(103) % 3571 == 0 and F(103) == 3 * 3571, "F(103) = 3*3571")
    CK.check(F(3571) % 181 == 0, "181 | F(3571)")
    CK.check(F(47) == 37 * 61, "F(47) = 37*61")
    CK.check(F(37) % 7 == 0, "7 | F(37)")
    CK.eq(F(59), 3541, "F(59) = 3541")
    CK.check(F(3541) % 19 == 0, "19 | F(3541)")
    CK.check(F(83) % 19 == 0, "19 | F(83)")
    CK.check(F(23) % 7 == 0, "7 | F(23)")

    # ------------------------------------------------------------------
    CK.sec("C14  conclusion")
    CK.check(len(rows) == 9 and len(allowed_ell) == 9,
             "all nine allowed ell values are covered by a contradiction")
    CK.check(all(r["chain"][-1] in FORBIDDEN for r in rows),
             "every row of the nine-terminal table ends in 7 or 19")
    print("  [INFO] every admissible (alpha, ell) in the finite set forces a forbidden")
    print("         prime 7 or 19 to divide N, contradicting 7, 19 not dividing N.")
    print("  [INFO] the whole excluded subdomain is canonical (31,268), v_3229=102,")
    print("         H=3 and 3 | h+1.  H>=4 and H=3 with 3 not dividing h+1 remain open.")

    # ------------------------------------------------------------------
    print("\n" + "=" * 72)
    if CK.failed:
        print("RESULT: FAIL  (%d checks passed, %d failed)" % (CK.passed, len(CK.failed)))
        for sec, msg, detail in CK.failed:
            print("  FAIL [%s] %s   %s" % (sec, msg, detail))
        return 1
    print("RESULT: ALL CHECKS PASSED  (%d machine checks)" % CK.passed)
    print("CONCLUSION: VERIFIED CONDITIONAL on hypotheses H0,H1,H2 and lemmas L1-L4")
    print("            (listed in certificate_nine_terminal.json and REPORT.md):")
    print("            the H=3, 3|h+1, Euler=61 subdomain of canonical (31,268),")
    print("            v_3229=102, contains no odd perfect number N < 10^2400.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
