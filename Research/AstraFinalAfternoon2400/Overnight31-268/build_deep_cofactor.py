#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_deep_cofactor.py -- DISCOVERY / packaging for the deep-cofactor
(SimultaneousHeights / SquareTarget item 3b) conditional certificate.

Statement produced (a pure integer statement about the two frozen blocks,
no odd-perfect-number hypothesis needed):

    A = Phi_269(31)/3229,  C = Phi_103(3229),  s = 3229,  F(x)=x^2+x+1.

    (i)  no positive divisor x of A satisfies s^58 | F(x);
    (ii) no positive divisor x of C satisfies s^53 | F(x).

Proof method (all finite, re-checked by verify_deep_cofactor.py):
  * the only roots of F mod s are the two values found by exhaustive search
    over 0..s-1; they are simple (2r+1 invertible mod s), so Hensel lifting
    gives exactly the two roots r1,r2 mod s^k;
  * both r1,r2 are > s^(k-2), hence every positive x with s^k | F(x)
    satisfies x >= min(r1,r2) > s^(k-2);
  * write y = Z/x; then y < Z/s^(k-2) < s^k because Z < s^(2k-2);
    and y = Z*x^{-1} = Z*r_i^{-1} mod s^k, so y is one of two explicitly
    computed least residues; neither divides Z.

Run:
    python build_deep_cofactor.py
"""

import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "certificate_deep_cofactor.json")

P = 31
VP = 268
S = 3229
VS = 102


def F(x):
    return x * x + x + 1


def roots_mod_s():
    return [x for x in range(S) if F(x) % S == 0]


def hensel_lift(root, k):
    """Lift a simple root of F modulo S to a root modulo S^k."""
    x = root % S
    mod = S
    for _ in range(1, k):
        newmod = mod * S
        w = (F(x) // mod) % S          # F(x) = mod * w (mod mod*S)
        t = (-w * pow(2 * x + 1, -1, S)) % S
        x = (x + t * mod) % newmod
        mod = newmod
    return x, mod


def build_block(name, Z, k):
    r0s = roots_mod_s()
    roots = []
    for r0 in r0s:
        r, mod = hensel_lift(r0, k)
        assert mod == S ** k
        assert F(r) % mod == 0
        roots.append(r)
    roots.sort()
    assert roots[0] > S ** (k - 2)
    assert Z < S ** (2 * k - 2)
    cand = []
    for r in roots:
        y = ((Z % (S ** k)) * pow(r, -1, S ** k)) % (S ** k)
        cand.append({"root": str(r), "y": str(y),
                     "y_divides_Z": (y > 0 and Z % y == 0)})
    return {
        "name": name,
        "definition": ("Phi_269(31)/3229" if name == "A" else "Phi_103(3229)"),
        "k": k,
        "root_mod_s": r0s,
        "roots": [str(r) for r in roots],
        "min_root_gt_s_pow_k_minus_2": roots[0] > S ** (k - 2),
        "Z_lt_s_pow_2k_minus_2": Z < S ** (2 * k - 2),
        "Z_decimal_digits": len(str(Z)),
        "candidates": cand,
        "conclusion": ("no positive divisor x of %s satisfies "
                       "3229^%d | F(x)" % (name, k)),
    }


def main():
    phi269 = (P ** 269 - 1) // (P - 1)
    A = phi269 // S
    C = (S ** 103 - 1) // (S - 1)
    assert phi269 % S == 0
    blocks = [build_block("A", A, 58), build_block("C", C, 53)]
    for b in blocks:
        assert not any(c["y_divides_Z"] for c in b["candidates"]), b["name"]
    cert = {
        "schema": "overnight31-268/deep-cofactor/v1",
        "title": "Deep internal square-source exclusion (3229-adic depth) for "
                 "the two frozen blocks A = Phi_269(31)/3229 and C = Phi_103(3229)",
        "role": "claims bundle; verify_deep_cofactor.py is the independent "
                "verification entry point",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "constants": {"p": P, "v_p": VP, "s": S, "v_s": VS,
                      "F": "x^2+x+1"},
        "blocks": blocks,
        "scope": {
            "covers": "divisors x of A with v_3229(F(x)) >= 58, and divisors x "
                      "of C with v_3229(F(x)) >= 53",
            "does_not_cover": "divisors of A with v_3229(F(x)) in [38,57], "
                              "divisors of C with v_3229(F(x)) in [38,52], "
                              "and square sources outside A*C",
            "interpretation": "in the H=3 layer of canonical (31,268) with "
                              "v_3229 = 102, no internal square source x | A "
                              "has 3229-adic depth >= 58 and none x | C has "
                              "depth >= 53; the shallower depth window 38..57 / "
                              "38..52 (SquareTarget item 3) is NOT closed here",
        },
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(cert, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("[deep-cofactor] wrote", OUT)
    for b in blocks:
        print("[deep-cofactor] block %s: k=%d, roots > s^(k-2): %s, "
              "Z < s^(2k-2): %s, candidate y | Z: %r"
              % (b["name"], b["k"], b["min_root_gt_s_pow_k_minus_2"],
                 b["Z_lt_s_pow_2k_minus_2"],
                 [c["y_divides_Z"] for c in b["candidates"]]))


if __name__ == "__main__":
    main()
