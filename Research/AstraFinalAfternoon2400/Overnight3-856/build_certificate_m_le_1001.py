#!/usr/bin/env python3
"""OPTIONAL extension (task-7): enumerate all odd multipliers m <= 1001 with gcd(m,6) = 1
over the same window 680 <= s <= 856 for the canonical root (3,856), E3 alpha=1.

For each (m,s) the candidate Euler prime is q_{m,s} = 2*m*3^s - 1 (q+1 = 2*m*3^s is fully
factored for every m).  Composite cases get a certificate (explicit prime divisor or Fermat /
Miller-Rabin witness); genuinely prime q are listed as SURVIVORS with a full Lucas n+1
primality proof.  Scope: m <= 1001, 680 <= s <= 856; NOT a closure of the key.

Discovery of congruence families: for every prime p <= 300000 the powers 3^e (mod p) are
tabulated (e up to min(ord_p(3)-1, 856)); for each m the target (2m)^{-1} mod p is looked up.
If it occurs at e and ord_p(3) <= 856, the residue class s == e (mod ord_p(3)) is a family
(listed when it has >= 2 window members); if it occurs at e with the order not fully seen in
the window, or the class has one member, p is recorded as an individual prime divisor of
q_{m,e}.  The acceptance verifier re-checks every family and every divisor exactly.
"""
import json, math, sys, time
from datetime import datetime, timezone

import build_certificate_v2 as B


def q_of(m, s):
    return 2 * m * 3 ** s - 1

LO, HI = 680, 856
S = list(range(LO, HI + 1))
M_MAX = 1001
P = 300000


def primes_upto(N):
    c = bytearray([1]) * (N + 1)
    c[0] = c[1] = 0
    for i in range(2, int(N ** 0.5) + 1):
        if c[i]:
            c[i * i::i] = bytearray(len(c[i * i::i]))
    return [i for i in range(2, N + 1) if c[i]]


def main():
    t0 = time.time()
    mults = [m for m in range(1, M_MAX + 1, 2) if math.gcd(m, 6) == 1]
    print("multipliers:", len(mults))
    families = {m: [] for m in mults}
    singles = {m: {} for m in mults}
    ps = primes_upto(P)
    for p in ps:
        if p in (2, 3):
            continue
        vals = {}
        x = 1
        ordp = None
        for e in range(0, 857):
            if x in vals:
                ordp = e
                break
            vals[x] = e
            x = x * 3 % p
        inv2 = pow(2, -1, p)
        for m in mults:
            if m % p == 0:
                continue
            target = inv2 * pow(m, -1, p) % p
            e = vals.get(target)
            if e is None:
                continue
            if ordp is not None:
                members = [s for s in S if s % ordp == e]
                if len(members) >= 2:
                    families[m].append({"p": p, "order": ordp, "e": e, "members": members})
                elif len(members) == 1:
                    singles[m][members[0]] = p
            elif LO <= e <= HI:
                singles[m][e] = p
    print("family discovery done in %.1f s" % (time.time() - t0))

    survivors = []
    blocks = {}
    for m in mults:
        fams = families[m]
        covered = sorted({s for f in fams for s in f["members"]})
        remaining = [s for s in S if s not in set(covered)]
        records = []
        surv_here = []
        for s in remaining:
            q = q_of(m, s)
            assert q % 4 == 1 and 2 < q < B.BUDGET and q + 1 == 2 * m * 3 ** s
            divisor = singles[m].get(s)
            if divisor is not None:
                assert B.is_prime(divisor)
                assert 1 < divisor < q and q % divisor == 0, (m, s, divisor)
                records.append({"s": s, "divisor": divisor, "divisor_bits": divisor.bit_length(),
                                "divisor_is_prime": True,
                                "divisor_provenance": "order-3 discrete-log scan, primes p <= 300000",
                                "fermat_base": None, "mr_witness_base": None,
                                "gcd_witness_base": None})
                continue
            if pow(2, q - 1, q) != 1:
                records.append({"s": s, "divisor": None, "divisor_bits": None,
                                "divisor_is_prime": None, "divisor_provenance": None,
                                "fermat_base": 2, "mr_witness_base": None,
                                "gcd_witness_base": None})
                continue
            sv = B.lucas_nplus1_survivor(m, s)     # full primality proof if q is prime
            if sv is not None:
                surv_here.append(s)
                survivors.append(sv)
                continue
            wit = B.find_composite_witness(q)
            assert wit is not None, ("no compositeness witness", m, s)
            kind, base = wit
            records.append({"s": s, "divisor": None, "divisor_bits": None,
                            "divisor_is_prime": None, "divisor_provenance": None,
                            "fermat_base": base if kind == "fermat" else None,
                            "mr_witness_base": base if kind == "miller-rabin" else None,
                            "gcd_witness_base": base if kind == "gcd" else None})
        blocks[str(m)] = {
            "m": m,
            "families": fams,
            "family_covered": covered,
            "remaining": remaining,
            "records": records,
            "survivors": surv_here,
            "counts": {"indices": 177, "family_covered": len(covered),
                       "remaining": len(remaining), "records": len(records),
                       "survivors": len(surv_here)},
        }
        if m % 50 == 1 or m in (5, 17, 1001):
            print(" m=%4d families %2d covered %3d remaining %3d records %3d survivors %d  (%.0f s)"
                  % (m, len(fams), len(covered), len(remaining), len(records), len(surv_here),
                     time.time() - t0))

    survivors_sorted = sorted(survivors, key=lambda r: (r["m"], r["s"]))
    total = {"multipliers": len(mults), "indices": 177 * len(mults),
             "family_covered": sum(b["counts"]["family_covered"] for b in blocks.values()),
             "remaining": sum(b["counts"]["remaining"] for b in blocks.values()),
             "records": sum(b["counts"]["records"] for b in blocks.values()),
             "survivors": len(survivors_sorted),
             "records_with_divisor": sum(1 for b in blocks.values() for r in b["records"]
                                         if r["divisor"] is not None),
             "records_fermat_only": sum(1 for b in blocks.values() for r in b["records"]
                                        if r["divisor"] is None and r["fermat_base"] is not None)}
    assert total["family_covered"] + total["remaining"] == total["indices"]
    assert total["records"] + total["survivors"] == total["remaining"]
    assert all(sv["external"] for sv in survivors_sorted), "non-external prime survivor found"

    cert = {
        "schema": "opn-root3-856-e3-alpha1-multiplier-window-cert",
        "version": 2,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "statement": (
            "OPTIONAL EXTENSION, scope m <= 1001.  For the canonical root (3,856) (3^856 || N, N "
            "odd perfect, N <= 10^2400, banned 7,11,13,19,31) in the E3 domain (external Euler "
            "prime q, alpha = 1), for every odd multiplier m <= 1001 with gcd(m,6)=1 and every "
            "depth 680 <= s = v3(q+1) <= 856, the only possible Euler prime is q = 2m*3^s - 1.  "
            "All such q are composite except the explicitly listed SURVIVORS (prime q with full "
            "Lucas n+1 primality proofs), which remain open Euler-prime branches.  This does NOT "
            "close (3,856) or any shard, and m <= 1001 is a declared bound, not an exhaustion."
        ),
        "scope": {
            "root_prime": 3, "root_exponent": 856,
            "euler_role": "external Euler prime, alpha = 1",
            "multipliers": mults,
            "m_max": M_MAX,
            "s_lo": LO, "s_hi": HI, "window_size": 177, "N_max": "10^2400",
            "integer": "q_{m,s} = 2*m*3^s - 1 (candidate Euler prime; m odd, gcd(m,6)=1)",
            "derivation": (
                "q+1 = 2*3^s*m with m odd, gcd(m,6)=1, so for fixed m the only candidate Euler "
                "prime at depth s is q = 2*m*3^s - 1.  The window 680 <= s <= 856 is the theory "
                "input of MultiplierWindows.md / VerificationPlan.md item 2 and is independent "
                "of m.  All odd m <= 1001 coprime to 6 are enumerated (334 multipliers)."
            ),
            "conclusion": (
                "For every enumerated (m,s): q_{m,s} is composite unless listed as a survivor. "
                "Composite counts: family-covered and individually certified (explicit divisor "
                "or Fermat/Miller-Rabin witness).  Survivors are prime external Euler-prime "
                "candidates and stay OPEN."
            ),
        },
        "blocks": blocks,
        "survivors": survivors_sorted,
        "counts_total": total,
    }
    with open("certificate_m_le_1001.json", "w") as fh:
        json.dump(cert, fh, indent=1)
        fh.write("\n")
    print("wrote certificate_m_le_1001.json in %.1f s" % (time.time() - t0))
    print(" totals:", total)
    print(" survivors:", [(r["m"], r["s"], r["q_digits"]) for r in survivors_sorted])
    return 0


if __name__ == "__main__":
    sys.exit(main())
