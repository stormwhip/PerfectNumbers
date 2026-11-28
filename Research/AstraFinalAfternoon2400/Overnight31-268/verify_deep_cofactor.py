#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_deep_cofactor.py -- independent stdlib-only verifier for
certificate_deep_cofactor.json.

Re-derives, from the frozen integers only (no network, no libraries, no
odd-perfect-number hypothesis), the statement:

    A = Phi_269(31)/3229,  C = Phi_103(3229),  s = 3229,  F(x)=x^2+x+1.
    (i)  no positive divisor x of A satisfies s^58 | F(x);
    (ii) no positive divisor x of C satisfies s^53 | F(x).

This closes the *deep* part (depth >= 58 in A, >= 53 in C) of the
SquareTarget / SimultaneousHeights internal-source question.  It does NOT
close the shallower window depth 38..57 (A) / 38..52 (C).

Run:
    python -I -S -B -X int_max_str_digits=0 verify_deep_cofactor.py

Exit status 0 means every machine check passed.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CERT_PATH = os.path.join(HERE, "certificate_deep_cofactor.json")
if len(sys.argv) > 1:
    CERT_PATH = sys.argv[1]

P = 31
S = 3229


def F(x):
    return x * x + x + 1


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = []
        self.section = ""

    def sec(self, title):
        self.section = title
        print("\n== %s ==" % title)

    def check(self, cond, msg):
        if cond:
            self.passed += 1
            print("  [PASS] %s" % msg)
        else:
            self.failed.append((self.section, msg))
            print("  [FAIL] %s" % msg)


CK = Checker()


def roots_mod_s():
    """Exhaustive search for roots of F modulo the prime s."""
    return [x for x in range(S) if F(x) % S == 0]


def hensel_lift(root, k):
    """Independent Hensel lift of a simple root of F modulo S to modulo S^k.

    Given F(x) = mod*w with mod = S^j, the lift x + t*mod must satisfy
    w + t*(2x+1) = 0 (mod S); the derivative 2x+1 is invertible mod S because
    S is odd and S does not divide the discriminant -3.
    """
    x = root % S
    mod = S
    for _ in range(1, k):
        newmod = mod * S
        w = (F(x) // mod) % S
        inv = pow(2 * x + 1, -1, S)
        t = (-w * inv) % S
        x = (x + t * mod) % newmod
        mod = newmod
    return x, mod


def main():
    with open(CERT_PATH, "r", encoding="utf-8") as fh:
        cert = json.load(fh)

    CK.sec("D0  schema / constants")
    CK.check(cert.get("schema") == "overnight31-268/deep-cofactor/v1",
             "schema identifier")
    const = cert["constants"]
    CK.check((const["p"], const["v_p"], const["s"], const["v_s"]) == (31, 268, 3229, 102),
             "frozen prefix p=31^268, s=3229^102")
    CK.check(const["F"] == "x^2+x+1", "F(x) = x^2+x+1")

    CK.sec("D1  the two blocks A and C")
    phi269 = (P ** 269 - 1) // (P - 1)
    CK.check(phi269 % S == 0, "3229 divides Phi_269(31)")
    A = phi269 // S
    C = (S ** 103 - 1) // (S - 1)
    CK.check(A > 1 and C > 1, "A,C > 1")
    CK.check(A % S != 0 and C % S != 0, "s does not divide A or C")
    CK.check(len(str(A)) == 397 and len(str(C)) == 358,
             "A has 397 and C has 358 decimal digits")

    CK.sec("D2  roots of F modulo s")
    r0s = roots_mod_s()
    CK.check(r0s == [914, 2314], "exhaustive search: roots of F mod 3229 are 914, 2314")
    CK.check(len(r0s) == 2, "exactly two roots modulo s")
    for r0 in r0s:
        CK.check(F(r0) % S == 0, "F(%d) = 0 mod 3229" % r0)
        CK.check((2 * r0 + 1) % S != 0,
                 "derivative 2r+1 invertible mod 3229 at r=%d (simple root)" % r0)
        CK.check(pow(2 * r0 + 1, -1, S) * (2 * r0 + 1) % S == 1,
                 "inverse of derivative exists at r=%d" % r0)

    CK.sec("D3  Hensel lifts and the deep-cofactor bounds")
    blocks = cert["blocks"]
    CK.check([b["name"] for b in blocks] == ["A", "C"], "blocks are A and C")
    expected = {"A": (A, 58), "C": (C, 53)}
    for block in blocks:
        name = block["name"]
        Z, k = expected[name]
        CK.check(block["k"] == k, "%s: threshold k = %d" % (name, k))
        mod = S ** k
        roots = []
        for r0 in r0s:
            r, boxmod = hensel_lift(r0, k)
            CK.check(boxmod == mod, "%s: lift modulus is s^%d" % (name, k))
            CK.check(F(r) % mod == 0, "%s: F(root) = 0 mod s^%d" % (name, k))
            roots.append(r)
        roots.sort()
        CK.check(len(set(roots)) == 2, "%s: two distinct lifted roots mod s^k" % name)
        cert_roots = sorted(int(x) for x in block["roots"])
        CK.check(cert_roots == roots,
                 "%s: certificate lists exactly the two independently lifted roots" % name)
        # simple-root + Hensel => these are the only roots mod s^k
        CK.check(all((2 * r + 1) % S != 0 for r in roots),
                 "%s: lifted roots are simple mod s, so Hensel lifting is unique" % name)
        # every positive x with s^k | F(x) is >= min(roots)
        minroot = roots[0]
        CK.check(minroot > S ** (k - 2),
                 "%s: min root > s^(k-2)  (%d > %d digits)"
                 % (name, len(str(minroot)), (k - 2)))
        CK.check(block["min_root_gt_s_pow_k_minus_2"],
                 "%s: certificate asserts min root > s^(k-2)" % name)
        CK.check(Z < S ** (2 * k - 2),
                 "%s: Z < s^(2k-2) = s^%d (needed for y < s^k)" % (name, 2 * k - 2))
        CK.check(block["Z_lt_s_pow_2k_minus_2"],
                 "%s: certificate asserts Z < s^(2k-2)" % name)
        # candidate cofactors
        cand = block["candidates"]
        CK.check(len(cand) == 2, "%s: exactly two cofactor candidates" % name)
        seen_y = []
        for i, r in enumerate(roots):
            y = ((Z % mod) * pow(r, -1, mod)) % mod
            seen_y.append(y)
            c = cand[i]
            CK.check(int(c["root"]) == r, "%s: candidate %d root matches" % (name, i))
            CK.check(int(c["y"]) == y, "%s: candidate %d cofactor y matches" % (name, i))
            CK.check(0 < y < mod, "%s: candidate %d satisfies 0 < y < s^k" % (name, i))
            divides = (Z % y == 0)
            CK.check(divides == c["y_divides_Z"],
                     "%s: candidate %d divisibility flag matches the certificate"
                     % (name, i))
            CK.check(not divides,
                     "%s: candidate %d cofactor y does NOT divide Z" % (name, i))
        CK.check(len(set(seen_y)) == 2, "%s: two candidate cofactors are distinct" % name)
        print("  [INFO] %s: any divisor x | %s with s^%d | F(x) would have"
              % (name, name, k))
        print("         x >= min(root) > s^%d and y = %s/x < s^%d, so y would be one"
              % (k - 2, name, k))
        print("         of the two computed residues; neither divides %s." % name)

    CK.sec("D4  conclusion")
    for block in blocks:
        CK.check(all(not c["y_divides_Z"] for c in block["candidates"]),
                 "%s: complete candidate list contains no divisor" % block["name"])
    print("  [INFO] Hence: no positive divisor x of A has 3229^58 | F(x) and no")
    print("         positive divisor x of C has 3229^53 | F(x).  This is the deep")
    print("         part of the internal square-source question; the window")
    print("         depth 38..57 (A) / 38..52 (C) is not covered.")

    print("\n" + "=" * 72)
    if CK.failed:
        print("RESULT: FAIL (%d checks passed, %d failed)"
              % (CK.passed, len(CK.failed)))
        for sec, msg in CK.failed:
            print("  FAIL [%s] %s" % (sec, msg))
        return 1
    print("RESULT: ALL CHECKS PASSED (%d machine checks)" % CK.passed)
    print("CONCLUSION: VERIFIED (unconditional integer statement; no OPN hypothesis)")
    print("            no divisor of A has 3229-adic depth >= 58, none of C >= 53.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
