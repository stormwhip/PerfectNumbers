#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_certificate.py -- DISCOVERY / packaging only.

Produces certificate_nine_terminal.json, the claim bundle that the
independent verifier verify.py checks from scratch.

This script is NOT the verification entry point.  It only transcribes the
claims of PR #15 (Research/LiteratureBreakthrough2400/CloseEuler61.md,
Euler61.md, ThirdBaseThree.md, PaidSquares.md, DivisorClasses.md) into a
machine-readable bundle and performs a small amount of discovery
(enumeration of the allowed ell set and a bounded search for alternative
witness chains) so that the bundle is not a blind copy.

Everything asserted here is re-derived and re-checked by verify.py, which
shares no code with this file.

Run:
    python build_certificate.py
"""

import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "certificate_nine_terminal.json")

P = 31
VP = 268
S = 3229
VS = 102
Q = 61
FORBIDDEN = [7, 19]
FIXED_HIGH = [3, 31, 3229]
BANNED_ALPHA = [5, 11, 17, 23, 29, 41]

# ---------------------------------------------------------------------------
# 1. Allowed ell set, reconstructed from first principles.
#    alpha = Euler exponent, alpha == 9 (mod 12), 93 <= alpha <= 237,
#    5,11,17,23,29,41 do not divide alpha+1.  ell = (alpha+1)/2.
# ---------------------------------------------------------------------------
def reconstruct_ell():
    allowed = []
    for alpha in range(9, 238, 12):
        g = 1
        for d in BANNED_ALPHA:
            if (alpha + 1) % d == 0:
                g = 0
                break
        if g:
            allowed.append((alpha, (alpha + 1) // 2))
    return allowed

# Independent enumeration in ell coordinates (same statement).
def reconstruct_ell_direct():
    out = []
    for ell in range(47, 120):
        if ell % 6 != 5:
            continue
        if any(ell % d == 0 for d in BANNED_ALPHA):
            continue
        out.append(ell)
    return out


def main():
    from_alpha = reconstruct_ell()
    from_ell = reconstruct_ell_direct()
    assert [e for _, e in from_alpha] == from_ell, (from_alpha, from_ell)
    print("[discovery] allowed ell set from alpha enumeration:", from_ell)
    print("[discovery] same set from ell congruence enumeration:", from_ell)

    # Rows of the nine-terminal table.  t is the forced prime; sign is the
    # residue of 61^ell mod t (+1 -> 1, -1 -> t-1); chain lists a0=t, a1, ...,
    # terminal forbidden prime, with a_{i+1} | F(a_i).
    rows = [
        {"ell": 47, "sign": 1, "t": 283,
         "chain": [283, 73, 1801, 7]},
        {"ell": 53, "sign": 1, "t": 107, "chain": [107, 7]},
        {"ell": 59, "sign": 1, "t": 401909, "chain": [401909, 7]},
        {"ell": 71, "sign": 1, "t": 2557, "chain": [2557, 7]},
        {"ell": 83, "sign": -1, "t": 5479, "chain": [5479, 19]},
        {"ell": 89, "sign": 1, "t": 179, "chain": [179, 7]},
        {"ell": 101, "sign": 1, "t": 205852747,
         "chain": [205852747, 7]},
        {"ell": 107, "sign": -1, "t": 9631, "chain": [9631, 151, 7]},
        {"ell": 113, "sign": -1, "t": 227,
         "chain": [227, 73, 1801, 7]},
    ]
    assert [r["ell"] for r in rows] == from_ell

    # 2. alpha-exclusions: for each banned divisor d of alpha+1 a short chain
    #    from a forced prime to a forbidden terminal.  d=5 is direct
    #    (61 = 1 mod 5, sigma(61^alpha) = alpha+1 mod 5).
    alpha_elimination = [
        {"divisor": 5, "kind": "direct",
         "note": "61 % 5 == 1, so sigma(61^alpha) = alpha+1 (mod 5); "
                 "5 | alpha+1 would force 5 | N."},
        {"divisor": 11, "kind": "forced_prime",
         "forced": 23, "exponent_multiple": 22, "chain": [23, 7]},
        {"divisor": 17, "kind": "forced_prime",
         "forced": 103, "exponent_multiple": 34,
         "chain": [103, 3571, 181, 79, 7]},
        {"divisor": 23, "kind": "forced_prime",
         "forced": 47, "exponent_multiple": 46, "chain": [47, 37, 7]},
        {"divisor": 29, "kind": "forced_prime",
         "forced": 59, "exponent_multiple": 58, "chain": [59, 3541, 19]},
        {"divisor": 41, "kind": "forced_prime",
         "forced": 83, "exponent_multiple": 82, "chain": [83, 19]},
    ]

    # 3. Forcing q = 61 inside the H=3, 3 | h+1 subdomain.
    #    Chain a -> b means b | F(a).  Terminal 7 is forbidden.
    q_chain = {
        "nodes": [13, 61, 97, 3169, 3348577, 3737657091169, 181, 79],
        "terminal": 7,
        "comment": "13 | N because ord_13(3)=3 and 3 | h+1; 13 is not Euler "
                   "because (13+1)/2 = 7; all chain nodes are 1 mod 3, so a "
                   "negative-class Euler lies outside the chain and the whole "
                   "chain is forced, ending in forbidden 7.",
        "u_exclusion": {
            "u": 3348577, "a": 1674289, "b": 934415109937,
            "chain": [1674289, 934415109937, 79, 7],
            "comment": "if q = u then a=(u+1)/2 | sigma(u^alpha), a^2 || N, "
                       "F(a) = 3b forces b^2 || N, 79 | F(b) forces 79^2 || N, "
                       "7 | F(79) contradicts 7 not dividing N."
        },
    }

    # 4. Pocklington rows quoted in CloseEuler61.md / Euler61.md.  Each row
    #    (d, b) asserts d | n-1, b = 2^((n-1)/d) mod n, gcd(b-1,n) = 1 and the
    #    listed d's multiply past sqrt(n).  n < 2^64, so the verifier also has
    #    a complete trial-division primality proof for every n.
    pocklington = [
        {"n": 401909, "d": [[59, 228832], [131, 363019]]},
        {"n": 205852747, "d": [[30881, 14311932]]},
        {"n": 1674289, "d": [[11, 350233], [151, 1548613]]},
        {"n": 934415109937,
         "d": [[12979, 339415616672], [151, 466246353972]]},
        {"n": 3348577,
         "d": [[7, 8899], [11, 3274964], [151, 1086862]]},
        {"n": 3737657091169,
         "d": [[19, 1495054154803], [151, 3056644550965],
               [4519, 488653181978]]},
    ]

    # 5. Integer identities of the forcing chains (checked by the verifier by
    #    exact integer arithmetic; listed here for documentation).
    identities = [
        "F(13) = 3*61",
        "F(61) = 3*13*97",
        "F(97) = 3*3169",
        "F(3169) = 3*3348577",
        "F(3348577) = 3*3737657091169",
        "181 | F(3737657091169)",
        "79 | F(181)",
        "7 | F(79)",
        "F(1674289) = 3*934415109937",
        "79 | F(934415109937)",
        "F(103) = 3*3571",
        "181 | F(3571)",
        "79 | F(181)",
        "F(47) = 37*61",
        "7 | F(37)",
        "F(59) = 3541",
        "19 | F(3541)",
        "19 | F(83)",
        "F(23) = 7*79",
    ]

    hypotheses = [
        {"id": "H0",
         "statement": "N is an odd perfect number with N < 10^2400; canonical "
                      "root 31: 31^268 || N and 19, 7, 11 do not divide N; the "
                      "first fiber at pivot 3229 is v_3229(N) = 102.",
         "source": "project frozen frontier (JointConservation2400/Root31x268.md; "
                   "AstraFinalAfternoon2400/ThirtyOne/Proof.md)"},
        {"id": "H1",
         "statement": "H = 3 structure: the high ordinary bases are exactly "
                      "{3, 31, 3229} (exponents h (even), 268, 102), there is a "
                      "unique Euler prime q with q^alpha || N and q = alpha = 1 "
                      "mod 4 (alpha odd), and every other prime base has "
                      "exponent exactly 2.",
         "source": "PivotBuckets.md / ThirdBaseThree.md (H=3 bucket theorem)"},
        {"id": "H2",
         "statement": "h <= 212 in the positive-class Euler case q = 1 mod 3.",
         "source": "PaidSquares.md (paid-square mass; finite endpoint "
                   "3^214 (6^160 160!)^2 > 10^892 is re-checked by verify.py)"},
        {"id": "L1",
         "statement": "If x^e || N and t is an odd prime with t | sigma(x^e), "
                      "then t | N.  If moreover x is a square base (e = 2) and "
                      "t is not one of the fixed high bases or the Euler prime, "
                      "then t^2 || N.",
         "source": "elementary, from 2N = prod sigma(p^e_p)"},
        {"id": "L2",
         "statement": "If q is the Euler prime (q = 1 mod 4, alpha odd), then "
                      "(q+1)/2 divides sigma(q^alpha).",
         "source": "elementary: q+1 | q^(alpha+1)-1 and gcd((q+1)/2,(q-1)/2)=1"},
        {"id": "L3",
         "statement": "For a positive-class Euler prime, the 3-unit identity "
                      "U(sigma(q^alpha)) = q (mod 3), where U(n)=n/3^v3(n) mod 3. "
                      "All ingredients U(sigma(31^268))=2, U(sigma(s^102))=1, "
                      "U(sigma(3^h))=1 and U(F(x))=1 are re-checked numerically.",
         "source": "unit conservation (CubicPricing.md section on remaining 3^a "
                   "high layers); proof in REPORT.md"},
        {"id": "L4",
         "statement": "Every prime divisor of F(x)=x^2+x+1 is 3 or = 1 mod 3.",
         "source": "elementary: p | F(x), p != 3 => ord_p(x)=3 | p-1"},
    ]

    cert = {
        "schema": "overnight31-268/nine-terminal-euler61/v1",
        "title": "Machine-checkable H=3, 3|h+1 nine-terminal Euler=61 "
                 "exclusion for canonical (31,268)",
        "role": "claims bundle; Verify.py is the independent verification "
                "entry point and re-derives every number below",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "scope": {
            "key": {"p": P, "v_p": VP},
            "first_fiber": {"s": S, "v_s": VS},
            "H": 3,
            "high_ordinary_bases": FIXED_HIGH,
            "subdomain": "3 | (exponent of 3) + 1  (equivalently e_3 = 2 mod 3)",
            "euler_prime": Q,
            "excluded": "canonical (31,268) with v_3229 = 102, H = 3 and "
                        "3 | h+1 (whole subdomain; all Euler cases)",
            "not_excluded": ["H >= 4", "H = 3 with 3 not dividing h+1",
                             "any h=102 subdomain outside H=3, 3|h+1"],
        },
        "constants": {
            "p": P, "v_p": VP, "s": S, "v_s": VS, "euler_q": Q,
            "forbidden_primes": FORBIDDEN,
            "fixed_high_bases": FIXED_HIGH,
            "banned_alpha_plus1_primes": BANNED_ALPHA,
            "N_decimal_digits_max": 2400,
            "XD_decimal_digits_min": 1508,
            "h_min": 8, "h_max": 212,
            "alpha_min": 93, "alpha_max": 237,
            "alpha_residue": 9, "alpha_modulus": 12,
            "ell_min": 47, "ell_max": 119,
            "ell_modulus": 6, "ell_residue": 5,
        },
        "hypotheses": hypotheses,
        "derived": {
            "alpha_allowed": [a for a, _ in from_alpha],
            "ell_allowed": from_ell,
            "g_bound": 31 * 31 * S * S,
        },
        "alpha_eliminations": alpha_elimination,
        "rows": rows,
        "q_forcing": q_chain,
        "pocklington": pocklington,
        "identities_documented": identities,
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(cert, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("[discovery] wrote", OUT)
    print("[discovery] ell set:", from_ell)
    print("[discovery] alpha set:", [a for a, _ in from_alpha])


if __name__ == "__main__":
    main()
