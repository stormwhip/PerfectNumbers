#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent from-scratch audit of R2: Research/AstraFinalAfternoon2400/Overnight31-268.

Auditor: auditor-one (task-9).  Written WITHOUT importing or reading any
builder/discovery code of the worker.  It reads only the two certificates (the
CLAIMS), REPORT.md (for the honesty check, read separately) and recomputes
everything itself with exact integer arithmetic.

Covered:
  * A = Phi_269(31)/3229, C = Phi_103(3229), D = A*C, X = 31^268*3229^102:
    digit counts, v_3229(Phi_269(31)) = 1, all gcd/coprimality predicates,
    X*D > 10^1508, A < s^114, C < s^104;
  * 61^499 < 10^892 < 61^500  =>  alpha <= 499;
  * re-derivation of alpha = 9 mod 12 (3-unit identity + 3 does not divide
    alpha+1), of alpha < 261 (total-inflow product lemma L5: every numeric
    premise re-checked here) and of the domain
    {93,105,117,141,165,177,201,213,225} with ell set
    {47,53,59,71,83,89,101,107,113};
  * the six alpha bans (5 direct; 11,17,23,29,41 by forced prime + F-chain);
  * the q = 61 forcing chain 13->61->97->3169->3348577->3737657091169->181->79->7
    (arrow by arrow, exact division), and the u = 3348577 exclusion chain;
  * the nine-terminal table: 61^ell = +-1 mod t, t does not divide 60, t prime,
    t | sigma(61^alpha) exactly, every F(a)=a^2+a+1 arrow, terminal in {7,19};
  * the Pocklington rows (recomputed: pow(2,(n-1)/d,n), gcd(b-1,n)=1, prod d > sqrt(n));
  * the deep-cofactor block: exhaustive roots of F mod 3229, independent Hensel
    lifts, the two candidate cofactors y = Z*r^{-1} mod s^k, exact divisibility.

Run (required flags):
    python -I -S -B -X int_max_str_digits=0 audit_r2_268.py \
        <certificate_nine_terminal.json> <certificate_deep_cofactor.json>

Exit status 0 iff every independent check passes.
"""

import hashlib
import json
import math
import sys

P = 31
VP = 268
S = 3229
VS = 102
Q = 61
FORBIDDEN = (7, 11, 19)          # 7,11,19 are frozen as not dividing N (H0)
FIXED_HIGH = (3, 31, 3229)
BANNED = (5, 11, 17, 23, 29, 41)
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(n):
    """Deterministic primality for n < 3.317e24 (all targets here are <= 3.8e12)."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 2:
        return False
    for p in MR_BASES:
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in MR_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def order_mod(a, m):
    x, o = a % m, 1
    while x != 1:
        x = x * a % m
        o += 1
        if o > m:
            raise AssertionError("no order")
    return o


def valuation(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def unit3(n):
    """U(n) = (3-free part of n) mod 3, n != 0."""
    while n % 3 == 0:
        n //= 3
    return n % 3


def F(x):
    return x * x + x + 1


def sigma_61(alpha):
    return (Q ** (alpha + 1) - 1) // (Q - 1)


class Audit:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def sec(self, title):
        print("\n== %s ==" % title)

    def check(self, cond, msg, detail=""):
        if cond:
            self.passed += 1
            print("  [PASS] %s" % msg)
        else:
            self.failed.append((msg, detail))
            print("  [FAIL] %s   %s" % (msg, detail))


A = Audit()


def main(argv):
    if len(argv) < 3:
        print("usage: audit_r2_268.py <nine_terminal.json> <deep_cofactor.json>")
        return 2
    nt_path, dc_path = argv[1], argv[2]
    with open(nt_path, "rb") as fh:
        nt_raw = fh.read()
    with open(dc_path, "rb") as fh:
        dc_raw = fh.read()
    nt = json.loads(nt_raw.decode("utf-8"))
    dc = json.loads(dc_raw.decode("utf-8"))
    print("audit of nine-terminal certificate : %s" % nt_path)
    print("  sha256 = %s" % hashlib.sha256(nt_raw).hexdigest())
    print("audit of deep-cofactor certificate  : %s" % dc_path)
    print("  sha256 = %s" % hashlib.sha256(dc_raw).hexdigest())

    hs = [h for h in range(4, 213) if h % 2 == 0 and (h + 1) % 3 == 0]

    # ================================================================== 1. prefix
    A.sec("1  fixed prefix A, C, D, X")
    A.check(is_prime(P), "31 is prime")
    A.check(is_prime(S), "3229 is prime")
    A.check(is_prime(Q), "61 is prime")
    A.check(order_mod(3, P) == 30, "ord_31(3) = 30")
    A.check(order_mod(3, S) == 807, "ord_3229(3) = 807")
    A.check(order_mod(3, Q) == 10, "ord_61(3) = 10")
    A.check(order_mod(3, 13) == 3, "ord_13(3) = 3")

    phi269 = (P ** 269 - 1) // (P - 1)
    A.check(phi269 % S == 0, "3229 | Phi_269(31)")
    A.check(valuation(phi269, S) == 1, "v_3229(Phi_269(31)) = 1 exactly")
    Aa = phi269 // S
    Cc = (S ** 103 - 1) // (S - 1)
    Dd = Aa * Cc
    Xx = P ** VP * S ** VS
    A.check(Aa % S != 0, "3229 does not divide A (= Phi_269(31)/3229)")
    A.check(len(str(Aa)) == 397, "A has 397 decimal digits (got %d)" % len(str(Aa)))
    A.check(len(str(Cc)) == 358, "C has 358 decimal digits (got %d)" % len(str(Cc)))
    A.check(len(str(Dd)) == 755, "D = A*C has 755 decimal digits (got %d)" % len(str(Dd)))
    A.check(math.gcd(Aa, Cc) == 1, "gcd(A,C) = 1")
    A.check(math.gcd(Dd, Xx) == 1, "gcd(D,X) = 1")
    A.check(math.gcd(Q, Xx * Dd) == 1, "gcd(61,XD) = 1")
    A.check(math.gcd(13, Xx * Dd) == 1, "gcd(13,XD) = 1")
    A.check(Xx * Dd > 10 ** 1508, "X*D > 10^1508 (exact integer comparison)")
    A.check(Aa < S ** 114, "A < 3229^114 (deep-cofactor premise)")
    A.check(Cc < S ** 104, "C < 3229^104 (deep-cofactor premise)")
    A.check(Aa % 3 != 0 and Cc % 3 != 0 and Dd % 3 != 0, "3 does not divide D")
    A.check(Dd % P != 0, "31 does not divide D")
    A.check(Dd % S != 0, "3229 does not divide D")
    A.check(Dd % Q != 0, "61 does not divide D")
    A.check(Aa % 5 != 0 and Cc % 5 != 0, "5 does not divide D")
    A.check(Aa % P != 0 and Cc % P != 0, "31 does not divide A or C")
    A.check("3229" in str(S) and S == 3229, "pivot s = 3229 (frozen first fiber)")

    # ================================================================== 2. alpha < 500
    A.sec("2  weak Euler-exponent bound alpha <= 499")
    A.check(Q ** 499 < 10 ** 892, "61^499 < 10^892")
    A.check(Q ** 500 > 10 ** 892, "61^500 > 10^892")
    A.check(61 ** 500 > 10 ** 892, "61^500 > 10^892 (independent re-check)")
    # X*D | N, gcd(61,XD) = 1, N < 10^2400  =>  61^alpha < 10^2400 / 10^1508
    A.check(10 ** 2400 // 10 ** 1508 == 10 ** 892, "10^2400 / 10^1508 = 10^892")
    print("  [INFO] 61^alpha | N, X*D | N, gcd(61,XD)=1, N<10^2400, X*D>10^1508")
    print("         => 61^alpha < 10^892 => alpha <= 499.")

    # ================================================================== 3. alpha domain
    A.sec("3  re-derivation of alpha = 9 mod 12, alpha < 261, allowed alpha => ell set")
    # (a) Euler: q = alpha = 1 mod 4 (H0/H1 theory input)
    crt = [a for a in range(12) if a % 4 == 1 and (a + 1) % 3 == 1]
    A.check(crt == [9], "alpha = 1 mod 4 and alpha+1 = 1 mod 3 give alpha = 9 mod 12")
    for a in range(12, 200, 12):
        pass
    # (b) 3-unit identity: U(2N) = prod U(sigma(p^e)); every base value has U=1
    A.check(unit3(phi269) == 2, "U(sigma(31^268)) = 2")
    A.check(unit3(31 ** VP) == 1 and unit3(S ** VS) == 1,
            "the base values 31^268 and 3229^102 have 3-unit 1")
    A.check(unit3(Cc) == 1, "U(sigma(3229^102)) = 1")
    for h in hs:
        W = (3 ** (h + 1) - 1) // 2
        A.check(unit3(W) == 1, "h=%d: U(sigma(3^h)) = 1" % h)
    for r in range(1, 9):
        if r % 3 == 0:
            continue
        A.check(unit3(F(r)) == 1, "U(F(%d)) = 1 (x = %d mod 9)" % (r, r))
    A.check(P % 3 == 1 and S % 3 == 1 and Q % 3 == 1,
            "31 = 3229 = 61 = 1 mod 3, so U(q^alpha) = 1 for odd alpha")
    print("  [INFO] U(2N) = 2 (all base units are 1) and U(2N) = product of")
    print("         U(sigma(p^e)) = 2*1*1*U(sigma(61^alpha))*1, hence U(sigma(61^alpha))=1.")
    # (c) 3 does not divide alpha+1: F(61)=3*13*97 argument
    A.check(F(Q) == 3 * 13 * 97, "F(61) = 3*13*97 = %d" % F(Q))
    for m in range(3, 500, 3):
        sig = sigma_61(m - 1)
        A.check(sig % F(Q) == 0,
                "3 | m => F(61) | sigma(61^(m-1))  (m=%d)" % m)
    A.check(13 % 4 == 1 and (13 + 1) // 2 == 7, "(13+1)/2 = 7: 13 cannot be Euler")
    A.check(is_prime(97) and (97 + 1) // 2 == 49, "(97+1)/2 = 7^2: 97 cannot be Euler")
    A.check(is_prime(3169) and (3169 + 1) // 2 == 5 * 317,
            "(3169+1)/2 = 5*317: 3169 cannot be Euler")
    chain97 = [97, 3169, 3348577, 3737657091169, 181, 79]
    for i in range(len(chain97) - 1):
        A.check(F(chain97[i]) % chain97[i + 1] == 0,
                "%d | F(%d) exact (97-chain)" % (chain97[i + 1], chain97[i]))
    A.check(F(79) % 7 == 0, "7 | F(79) exact (97-chain terminal)")
    print("  [INFO] if 3|alpha+1 then 13,97 | sigma(61^alpha), 97^2||N, and the")
    print("         97-chain ends at forbidden 7 => 3 does not divide alpha+1.")
    # (d) v_3(E) = 0 then, hence sigma(61^alpha) = 1 mod 3, forcing alpha+1 = 1 mod 3
    for alpha in range(1, 500):
        if alpha % 2 == 1 and alpha % 4 == 1 and (alpha + 1) % 3 != 0:
            A.check(valuation(sigma_61(alpha), 3) == 0,
                    "3 does not | alpha+1 => v_3(sigma(61^%d)) = 0" % alpha)
    A.check(all((sigma_61(a) % 3) == ((a + 1) % 3)
                for a in range(1, 500) if a % 2 == 1 and a % 4 == 1),
            "sigma(61^alpha) = alpha+1 mod 3 for all odd alpha < 500")
    # (e) L5: total-inflow product => alpha < 261.  Re-check every numeric premise.
    A.check(all(valuation(Aa, r) == 0 for r in (3, P, S, Q)), "D free of 3,31,3229,61")
    for h in hs:
        W = (3 ** (h + 1) - 1) // 2
        A.check(all(W % r != 0 for r in (3, P, S, Q)),
                "h=%d: W = sigma(3^h) free of 3,31,3229,61" % h)
        A.check(W > 3 ** h, "h=%d: W > 3^h" % h)
    for alpha in sorted({a for a in range(1, 500) if a % 2 == 1 and a % 4 == 1}):
        E = (Q ** (alpha + 1) - 1) // (2 * (Q - 1))
        A.check(2 * E == sigma_61(alpha), "alpha=%d: 2E = sigma(61^alpha) exact" % alpha)
        A.check(valuation(E, P) <= 2, "alpha=%d: v_31(E) <= 2" % alpha)
        A.check(valuation(E, S) <= 2, "alpha=%d: v_3229(E) <= 2" % alpha)
        A.check(valuation(E, Q) == 0, "alpha=%d: 61 does not divide E" % alpha)
        A.check(valuation(E, 3) == valuation(alpha + 1, 3),
                "alpha=%d: v_3(E) = v_3(alpha+1)" % alpha)
        A.check(2 * E > Q ** alpha, "alpha=%d: E > 61^alpha/2" % alpha)
    g = P ** 2 * S ** 2
    A.check(g == 10019809801 and g < 10 ** 11, "g = 31^2*3229^2 < 10^11")
    A.check(2 * g * 10 ** 892 < 2 * 10 ** 903, "2*g*10^892 < 2*10^903")
    A.check(3 ** 16 * Q ** 522 > 2 * 10 ** 903, "3^16*61^522 > 2*10^903")
    print("  [INFO] L5 (prose lemma, divisibility re-argued): N = D*s*W*E*P and")
    print("         X*D*3^h*W*61^alpha*(E/g) divides N; with W>3^h, E>61^alpha/2,")
    print("         X*D>10^1508, N<10^2400: 3^(2h)*61^(2alpha) < 2g*10^892 < 2*10^903.")
    print("         h>=8 and alpha>=261 would give 3^16*61^522 > 2*10^903: contradiction.")
    print("         => alpha < 261.")
    # (f) reduce to the nine-element set
    for a in range(9, 93, 12):
        A.check(any((a + 1) % d == 0 for d in BANNED),
                "alpha=%d < 93 is excluded by a banned divisor of alpha+1" % a)
    A.check((249 + 1) % 5 == 0, "alpha=249 (last =9 mod 12 below 261) excluded: 5 | 250")
    A.check((237 + 1) % 17 == 0, "alpha=237 excluded: 17 | 238")
    allowed_alpha = [a for a in range(9, 238, 12)
                     if all((a + 1) % d != 0 for d in BANNED)]
    expect_alpha = [93, 105, 117, 141, 165, 177, 201, 213, 225]
    A.check(allowed_alpha == expect_alpha,
            "allowed alpha = %r" % (allowed_alpha,))
    A.check(nt["derived"]["alpha_allowed"] == allowed_alpha,
            "certificate alpha_allowed equals independent re-derivation")
    allowed_ell = [(a + 1) // 2 for a in allowed_alpha]
    expect_ell = [47, 53, 59, 71, 83, 89, 101, 107, 113]
    A.check(allowed_ell == expect_ell, "ell set = (alpha+1)/2 = %r" % (allowed_ell,))
    # independent ell-coordinate enumeration
    direct = [ell for ell in range(47, 120)
              if ell % 6 == 5 and all(ell % d != 0 for d in BANNED)]
    A.check(direct == allowed_ell, "ell-coordinate enumeration agrees: %r" % (direct,))
    for ell in range(47, 120):
        if ell % 6 == 5 and not is_prime(ell):
            A.check(any(ell % d == 0 for d in BANNED),
                    "composite ell=%d dies on a banned divisor" % ell)
    A.check(nt["derived"]["ell_allowed"] == allowed_ell,
            "certificate ell_allowed equals independent re-derivation")
    A.check(nt["derived"]["g_bound"] == g, "certificate g_bound matches 31^2*3229^2")

    # ================================================================== 4. six bans
    A.sec("4  the six alpha bans (5,11,17,23,29,41)")
    elims = {e["divisor"]: e for e in nt["alpha_eliminations"]}
    A.check(sorted(elims) == sorted(BANNED), "certificate carries exactly the six bans")
    # d = 5 direct
    A.check(Q % 5 == 1, "61 = 1 mod 5, so sigma(61^alpha) = alpha+1 mod 5")
    for alpha in range(1, 500):
        if alpha % 2 == 1 and alpha % 4 == 1 and (alpha + 1) % 5 == 0:
            A.check(sigma_61(alpha) % 5 == 0,
                    "5 | alpha+1 => 5 | sigma(61^%d)" % alpha)
    A.check(elims[5]["kind"] == "direct", "d=5 ban is direct (no forced prime)")
    # forced primes: t_d with 61^(2d) = 1 mod t_d, t_d not dividing 60, prime
    for d in (11, 17, 23, 29, 41):
        e = elims[d]
        t = e["forced"]
        A.check(e["kind"] == "forced_prime", "d=%d: ban kind is forced_prime" % d)
        A.check(e["exponent_multiple"] == 2 * d,
                "d=%d: exponent multiple is 2d = %d" % (d, 2 * d))
        A.check(is_prime(t), "d=%d: forced prime %d is prime" % (d, t))
        A.check(t % 2 == 1 and 60 % t != 0 and t % 3 != 0 and t % 5 != 0,
                "d=%d: t=%d does not divide 60" % (d, t))
        A.check(pow(Q, 2 * d, t) == 1,
                "d=%d: 61^(2d) = 61^%d = 1 mod %d" % (d, 2 * d, t))
        A.check(t not in FIXED_HIGH and t != Q, "d=%d: t is a new prime base" % d)
        # alpha+1 even and d | alpha+1 => 2d | alpha+1 => t | sigma(61^alpha)
        for alpha in range(1, 500):
            if alpha % 2 == 1 and alpha % 4 == 1 and (alpha + 1) % d == 0:
                A.check((alpha + 1) % (2 * d) == 0,
                        "d=%d: alpha=%d, 2d | alpha+1" % (d, alpha))
                A.check(sigma_61(alpha) % t == 0,
                        "d=%d: t=%d | sigma(61^%d) exactly" % (d, t, alpha))
        # F-chain t -> ... -> forbidden
        chain = e["chain"]
        A.check(chain[0] == t, "d=%d: chain starts at the forced prime" % d)
        for i in range(len(chain) - 1):
            A.check(is_prime(chain[i]) and is_prime(chain[i + 1]),
                    "d=%d: chain node %d/%d prime" % (d, chain[i], chain[i + 1]))
            A.check(F(chain[i]) % chain[i + 1] == 0,
                    "d=%d: %d | F(%d) exact" % (d, chain[i + 1], chain[i]))
        A.check(chain[-1] in FORBIDDEN,
                "d=%d: chain terminates at a forbidden prime (%d)" % (d, chain[-1]))

    # ================================================================== 5. 5 does not divide N
    A.sec("5  the 5 does not divide N step (needed for the d=5 ban and L3)")
    A.check(P % 3 == 1 and S % 3 == 1, "31 = 3229 = 1 mod 3")
    # (a) 5 not Euler: 5^2 || N and I(N) >= I(3^8) I(5^2) I(13) I(31^268) > 2
    A.check(order_mod(3, 5) == 4, "ord_5(3) = 4")
    for h in hs:
        W = (3 ** (h + 1) - 1) // 2
        A.check(pow(3, h + 1, 5) != 1, "h=%d: 5 does not divide W (ord 4, h+1 odd)" % h)
        A.check((3 ** (h + 1) - 1) * (2 * 3 ** 8) >= (3 ** 9 - 1) * (2 * 3 ** h),
                "h=%d: I(3^h) >= I(3^8) (exact cross-multiplication)" % h)
    A.check(P * (P ** 269 - 1) > 960 * P ** 268,
            "I(31^268) > 32/31 (exact cross-multiplication)")
    A.check(9841 * 31 * 14 * 32 > 2 * 6561 * 25 * 13 * 31,
            "(9841/6561)(31/25)(14/13)(32/31) > 2 (exact integers)")
    # (b) 5 Euler: 5 divides none of D*s*W*E*P, contradicting 5^alpha || N
    A.check(Aa % 5 != 0 and Cc % 5 != 0, "5 does not divide D")
    for h in range(4, 935):
        if h % 2 == 0 and (h + 1) % 3 == 0:
            A.check(pow(3, h + 1, 5) != 1, "h=%d: 5 does not divide W" % h)
    A.check(all(F(r) % 5 != 0 for r in range(5)),
            "5 does not divide F(x) for any x mod 5 (L4: 5 = 2 mod 3)")
    for alpha in range(1, 500):
        if alpha % 2 == 1:
            A.check(((5 ** (alpha + 1) - 1) // 8) % 5 != 0,
                    "alpha=%d: 5 does not divide sigma(5^alpha)/2" % alpha)

    # ================================================================== 6. q = 61
    A.sec("6  forcing the Euler prime q = 61")
    qc = nt["q_forcing"]
    nodes = qc["nodes"]
    expect_nodes = [13, 61, 97, 3169, 3348577, 3737657091169, 181, 79]
    A.check(nodes == expect_nodes, "q-forcing chain nodes = %r" % (nodes,))
    A.check(qc["terminal"] == 7, "q-forcing terminal is 7")
    A.check(len(set(nodes)) == len(nodes), "chain nodes distinct")
    A.check(all(n % 3 == 1 for n in nodes),
            "all chain nodes = 1 mod 3 (negative-class Euler lies off the chain)")
    for h in hs:
        A.check(pow(3, h + 1, 13) == 1,
                "h=%d, 3|h+1: 13 | 3^(h+1)-1 = 2W, hence 13 | W | N" % h)
    for i, node in enumerate(nodes):
        A.check(is_prime(node), "chain node %d is prime" % node)
        A.check(node not in FIXED_HIGH, "chain node %d is not a fixed high base" % node)
        A.check(node not in FORBIDDEN, "chain node %d is not a forbidden prime" % node)
        if i + 1 < len(nodes):
            A.check(F(node) % nodes[i + 1] == 0,
                    "%d | F(%d) exact" % (nodes[i + 1], node))
    A.check(F(nodes[-1]) % 7 == 0, "7 | F(79) exact (terminal arrow)")
    # Euler-exclusion of every node, recomputed from (q+1)/2
    for node in nodes:
        A.check(node % 4 != 3 or node == 79,
                "node %d: q = 3 mod 4 is not Euler (only 79 is 3 mod 4)" % node)
        if node % 4 == 3:
            continue
        half = (node + 1) // 2
        hits = [t for t in (5, 7, 11, 19) if half % t == 0]
        if node == Q:
            A.check(not hits, "q=61: (61+1)/2 = 31 survives (31 is the fixed high base)")
            A.check(half == 31 and 31 in FIXED_HIGH,
                    "61 survives because (61+1)/2 = 31 is a frozen high base")
        elif node == 3348577:
            A.check(not hits, "u=3348577: (u+1)/2 = 1674289 is prime, survives the test")
        else:
            A.check(bool(hits),
                    "node %d excluded as Euler: (q+1)/2 forces forbidden prime %r"
                    % (node, hits))
    # u = 3348577 exclusion chain
    ue = qc["u_exclusion"]
    A.check(ue["u"] == 3348577 and ue["a"] == 1674289, "u = 3348577, a = (u+1)/2")
    A.check(is_prime(1674289), "a = 1674289 is prime")
    A.check(F(1674289) == 3 * 934415109937, "F(a) = 3*934415109937 exact")
    A.check(is_prime(934415109937), "b = 934415109937 is prime")
    A.check(F(934415109937) % 79 == 0, "79 | F(b) exact")
    A.check(is_prime(79) and F(79) % 7 == 0, "7 | F(79) exact")
    A.check(ue["chain"] == [1674289, 934415109937, 79, 7],
            "u-exclusion chain recorded exactly")
    print("  [INFO] hence: 13^2||N (13 not Euler), F(13)=3*61 => 61|N; if q is not a")
    print("         chain node every node has exponent 2 and 7|N follows; the only")
    print("         node surviving the Euler tests is 61 (u killed by its own chain).")

    # ================================================================== 7. nine rows
    A.sec("7  the nine-terminal table")
    rows = nt["rows"]
    A.check([r["ell"] for r in rows] == allowed_ell,
            "the nine rows cover exactly the nine allowed ell (order/none missing)")
    for row in rows:
        ell, t, sign = row["ell"], row["t"], row["sign"]
        alpha = 2 * ell - 1
        A.check(alpha in allowed_alpha, "ell=%d: alpha=2*ell-1=%d in allowed set"
                % (ell, alpha))
        A.check(is_prime(t), "ell=%d: t=%d prime" % (ell, t))
        A.check(t % 2 == 1 and t % 3 != 0 and t % 5 != 0 and t % 2 != 0,
                "ell=%d: t=%d not a divisor of 60" % (ell, t))
        A.check(t not in FIXED_HIGH and t != Q,
                "ell=%d: t=%d is a new prime base (not 3,31,3229,61)" % (ell, t))
        r = pow(Q, ell, t)
        want = 1 if sign == 1 else t - 1
        A.check(r == want, "ell=%d: 61^ell = %s1 mod %d (got %d)"
                % (ell, "+" if sign == 1 else "-", t, r))
        A.check(sign in (1, -1), "ell=%d: sign in {+1,-1}" % ell)
        sig = sigma_61(alpha)
        A.check(sig % t == 0,
                "ell=%d: t=%d divides sigma(61^%d) exactly" % (ell, t, alpha))
        # 61^(2ell) = 1 and gcd(t,60)=1 is the mathematical reason
        A.check(pow(Q, 2 * ell, t) == 1, "ell=%d: 61^%d = 1 mod %d" % (ell, 2 * ell, t))
        A.check(math.gcd(t, 60) == 1, "ell=%d: gcd(t,60)=1" % ell)
        chain = row["chain"]
        A.check(chain[0] == t, "ell=%d: chain starts at t" % ell)
        A.check(chain[-1] in FORBIDDEN,
                "ell=%d: chain terminal %d is forbidden (in {7,19} subset of {7,11,19})"
                % (ell, chain[-1]))
        for i in range(len(chain) - 1):
            a, b = chain[i], chain[i + 1]
            A.check(is_prime(a) and is_prime(b),
                    "ell=%d: chain nodes %d,%d prime" % (ell, a, b))
            A.check(F(a) % b == 0, "ell=%d: %d | F(%d) exact" % (ell, b, a))
        for node in chain[:-1]:
            A.check(node not in FIXED_HIGH and node != Q and node not in FORBIDDEN,
                    "ell=%d: intermediate node %d is a new prime base" % (ell, node))
        A.check(len(set(chain)) == len(chain), "ell=%d: chain nodes distinct" % ell)

    # ================================================================== 8. identities
    A.sec("8  documented chain identities (recomputed)")
    A.check(F(13) == 3 * Q, "F(13) = 3*61")
    A.check(F(Q) == 3 * 13 * 97, "F(61) = 3*13*97")
    A.check(F(97) == 3 * 3169, "F(97) = 3*3169")
    A.check(F(3169) == 3 * 3348577, "F(3169) = 3*3348577")
    A.check(F(3348577) == 3 * 3737657091169, "F(3348577) = 3*3737657091169")
    A.check(F(3737657091169) % 181 == 0, "181 | F(3737657091169)")
    A.check(F(181) % 79 == 0, "79 | F(181)")
    A.check(F(79) % 7 == 0, "7 | F(79)")
    A.check(F(1674289) == 3 * 934415109937, "F(1674289) = 3*934415109937")
    A.check(F(934415109937) % 79 == 0, "79 | F(934415109937)")
    A.check(F(103) == 3 * 3571, "F(103) = 3*3571")
    A.check(F(3571) % 181 == 0, "181 | F(3571)")
    A.check(F(47) == 37 * Q, "F(47) = 37*61")
    A.check(F(37) % 7 == 0, "7 | F(37)")
    A.check(F(59) == 3541, "F(59) = 3541")
    A.check(F(3541) % 19 == 0, "19 | F(3541)")
    A.check(F(83) % 19 == 0, "19 | F(83)")
    A.check(F(23) % 7 == 0, "7 | F(23)")

    # ================================================================== 9. Pocklington
    A.sec("9  Pocklington rows (recomputed, plus independent primality)")
    targets = sorted(pk["n"] for pk in nt["pocklington"])
    A.check(targets == sorted([401909, 205852747, 1674289, 934415109937,
                               3348577, 3737657091169]),
            "certificate carries exactly the six Pocklington targets")
    for pk in nt["pocklington"]:
        n = pk["n"]
        A.check(is_prime(n), "n=%d prime (deterministic MR / trial division)" % n)
        A.check(n < 2_000_000 ** 2, "n=%d inside the claimed trial-division range" % n)
        A.check(pow(2, n - 1, n) == 1, "2^(n-1) = 1 mod %d" % n)
        prod, seen = 1, set()
        for d, b in pk["d"]:
            A.check(is_prime(d), "d=%d prime" % d)
            A.check((n - 1) % d == 0, "d=%d divides n-1" % d)
            A.check(pow(2, (n - 1) // d, n) == b,
                    "b=%d = 2^((n-1)/d) mod n for n=%d,d=%d" % (b, n, d))
            A.check(math.gcd(b - 1, n) == 1, "gcd(b-1,n)=1 for n=%d,d=%d" % (n, d))
            A.check(d not in seen, "d=%d distinct" % d)
            seen.add(d)
            prod *= d
        A.check(prod > math.isqrt(n), "product of d's > sqrt(n) for n=%d" % n)

    # ================================================================== 10. deep cofactor
    A.sec("10  deep internal-square-source exclusion (A and C)")
    phi269b = (P ** 269 - 1) // (P - 1)
    Ab = phi269b // S
    Cb = (S ** 103 - 1) // (S - 1)
    expected = {"A": (Ab, 58), "C": (Cb, 53)}
    A.check([b["name"] for b in dc["blocks"]] == ["A", "C"], "blocks are A and C")
    roots0 = [x for x in range(S) if F(x) % S == 0]
    A.check(roots0 == [914, 2314], "exhaustive search: F(x)=0 mod 3229 iff x in {914,2314}")
    for r0 in roots0:
        A.check(math.gcd((2 * r0 + 1) % S, S) == 1,
                "root r=%d is simple (F'(r) invertible mod 3229)" % r0)
    for block in dc["blocks"]:
        name = block["name"]
        Z, k = expected[name]
        A.check(block["k"] == k, "%s: threshold k = %d" % (name, k))
        mod = S ** k
        # independent Hensel lift, written from scratch
        lifted = []
        for r0 in roots0:
            x, j = r0 % S, 1
            while j < k:
                assert F(x) % (S ** j) == 0, "lift invariant"
                w = (F(x) // (S ** j)) % S
                inv = pow((2 * x + 1) % S, -1, S)
                t = (-w * inv) % S
                x = (x + t * (S ** j)) % (S ** (j + 1))
                j += 1
            A.check(F(x) % mod == 0, "%s: lifted root satisfies F(root)=0 mod s^%d"
                    % (name, k))
            lifted.append(x)
        lifted.sort()
        A.check(len(set(lifted)) == 2, "%s: two distinct roots mod s^k" % name)
        cert_roots = sorted(int(x) for x in block["roots"])
        A.check(cert_roots == lifted,
                "%s: certificate roots equal the independent Hensel lifts" % name)
        A.check(min(lifted) > S ** (k - 2),
                "%s: min lifted root > s^(k-2) = s^%d" % (name, k - 2))
        A.check(block["min_root_gt_s_pow_k_minus_2"] is True,
                "%s: certificate asserts min root > s^(k-2)" % name)
        A.check(Z < S ** (2 * k - 2),
                "%s: Z < s^(2k-2) = s^%d" % (name, 2 * k - 2))
        A.check(block["Z_lt_s_pow_2k_minus_2"] is True,
                "%s: certificate asserts Z < s^(2k-2)" % name)
        A.check(block["Z_decimal_digits"] == len(str(Z)),
                "%s: certificate Z digit count = %d" % (name, len(str(Z))))
        cands = block["candidates"]
        A.check(len(cands) == 2, "%s: exactly two candidate cofactors" % name)
        ys = []
        for i, r in enumerate(lifted):
            y = ((Z % mod) * pow(r, -1, mod)) % mod
            ys.append(y)
            A.check(int(cands[i]["root"]) == r, "%s: candidate %d root matches" % (name, i))
            A.check(int(cands[i]["y"]) == y, "%s: candidate %d y matches" % (name, i))
            A.check(0 < y < mod, "%s: candidate %d satisfies 0 < y < s^k" % (name, i))
            A.check(Z % y != 0, "%s: candidate %d y does NOT divide Z" % (name, i))
            A.check(cands[i]["y_divides_Z"] is False,
                    "%s: certificate records y_divides_Z = false for candidate %d"
                    % (name, i))
        A.check(len(set(ys)) == 2, "%s: the two candidate cofactors are distinct" % name)
        print("  [INFO] any divisor x | %s with s^%d | F(x) has x >= min root > s^%d"
              % (name, k, k - 2))
        print("         and y = %s/x < s^%d with y = Z*r^-1 mod s^%d; neither candidate"
              % (name, k, k))
        print("         divides Z, so no such x exists.")

    # ================================================================== 11. consistency
    A.sec("11  certificate internal consistency / declared scope")
    A.check(nt["scope"]["H"] == 3, "nine-terminal certificate scope H = 3")
    A.check(nt["scope"]["euler_prime"] == Q, "nine-terminal certificate Euler prime 61")
    A.check(nt["scope"]["high_ordinary_bases"] == [3, 31, 3229],
            "high ordinary bases {3,31,3229}")
    A.check(set(nt["scope"]["not_excluded"]) ==
            {"H >= 4", "H = 3 with 3 not dividing h+1",
             "any h=102 subdomain outside H=3, 3|h+1"},
            "certificate lists exactly the three open regions")
    A.check(dc["scope"]["covers"].startswith("divisors x of A"),
            "deep certificate states its covers/does-not-cover scope")
    A.check("38" in dc["scope"]["does_not_cover"] and "57" in dc["scope"]["does_not_cover"]
            and "38" in dc["scope"]["does_not_cover"]
            and "52" in dc["scope"]["does_not_cover"],
            "deep certificate names the open depth windows [38,57] / [38,52]")
    return finish()


def finish():
    print("\n" + "=" * 72)
    if A.failed:
        print("AUDIT R2: FAIL  (%d checks passed, %d failed)"
              % (A.passed, len(A.failed)))
        for msg, det in A.failed:
            print("  FAIL: %s   %s" % (msg, det))
        return 1
    print("AUDIT R2: ALL %d INDEPENDENT CHECKS PASSED" % A.passed)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
