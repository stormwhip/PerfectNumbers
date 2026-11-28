#!/usr/bin/env python3
"""Build the extended acceptance certificate for the (3,856) E3 alpha=1 multiplier window.

Extends task-5 (m=1) to the theory-named multipliers m = 5 and m = 17 of
Research/LiteratureBreakthrough2400/MultiplierWindows.md section 3.

Object.  For the canonical root (3,856) (3^856 || N, N odd perfect, N <= 10^2400, bans
7,11,13,19,31) in the E3 domain (external Euler prime q, alpha = 1) write
    q + 1 = 2 * 3^s * m,   m odd, gcd(m,6) = 1,  s = v3(q+1).
The theory input window is 680 <= s <= 856 (177 depths).  For a fixed multiplier m the only
possible Euler prime at depth s is
    q_{m,s} = 2*m*3^s - 1 .
It must be prime, so proving q_{m,s} composite for every (m,s) in the window excludes m.
Genuine primes are reported as SURVIVORS (open branches), never hidden.

Certificates:
  * congruence families: for a prime p with order r = ord_p(3), if 2m*3^e == 1 (mod p) then
    p | q_{m,s} for every s == e (mod r).  Families for m=5,17 were derived by the exhaustive
    discovery enumeration `families_%d.json` (all primes p <= 300000, exact multiplicative order
    and discrete logarithm); only families with >= 2 window members are listed as families.
    The verifier independently re-checks p prime, exact order of 3, the congruence, the member
    list s == e (mod r), and the exact integer division q_{m,s} % p == 0.
  * remaining (m,s): an explicit strict prime divisor (< 2^64, deterministic Miller-Rabin) when
    one was found (in-repo segmented sieve p < 10^9, and factordb API hints re-verified in-repo),
    and in every composite case a rigorous witness: base-2 Fermat witness pow(2, q-1, q) != 1
    (in the general code path also Miller-Rabin witnesses are supported).
  * survivors: a full Lucas n+1 primality proof (Brillhart-Lehmer-Selfridge 1975, Theorem 4),
    available because q+1 = 2*m*3^s is completely factored into tiny primes.  Conditions:
    Jacobi(d|q) = -1, p^2-4q = d, gcd(p,q)=1, U(q+1) == 0 (mod q), and U((q+1)/r) != 0 (mod q)
    for every prime r | q+1, where U is the Lucas sequence of parameters (p,q).

Discovery data are hints only; every divisor is re-divided exactly and every primality claim is
re-proved in this script and again by verify_certificate.py.
"""
import json, sys, math
from datetime import datetime, timezone

LO, HI = 680, 856
BUDGET = 10 ** 2400
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
MULTIPLIERS = (1, 5, 17)


def is_prime(n: int) -> bool:
    """Deterministic for n < 3.317e24, in particular for every n < 2^64."""
    if not isinstance(n, int) or n < 2:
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


def factor(n: int):
    """Complete prime factorisation of a small integer (order values, m <= 1001)."""
    out = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            e = 0
            while n % d == 0:
                n //= d
                e += 1
            out.append((d, e))
        d += 1 if d == 2 else 2
    if n > 1:
        out.append((n, 1))
    return out


def jacobi(a: int, n: int) -> int:
    """Jacobi symbol (a|n), n odd positive."""
    assert n > 0 and n % 2 == 1
    a %= n
    res = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                res = -res
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            res = -res
        a %= n
    return res if n == 1 else 0


def lucas_u(n: int, P: int, Q: int, N: int) -> int:
    """U_n(P,Q) mod N via the companion matrix [[P,-Q],[1,0]]^n (last row is U)."""
    def mm(A, B):
        return ((A[0] * B[0] + A[1] * B[2]) % N, (A[0] * B[1] + A[1] * B[3]) % N,
                (A[2] * B[0] + A[3] * B[2]) % N, (A[2] * B[1] + A[3] * B[3]) % N)
    R = (1 % N, 0, 0, 1 % N)
    A = (P % N, (-Q) % N, 1 % N, 0)
    while n:
        if n & 1:
            R = mm(R, A)
        A = mm(A, A)
        n >>= 1
    return R[2]


LUCAS_DS = (5, -7, 9, -11, 13, 17, 21, -15, 25, 29, -19, 33, 37, -23, 41, 45, -27, 49, 53,
            -31, 57, 61, -35, 65, 69, -39, 73, 77, -43, 81, 85, -47, 89, 93, -51, 97, 101)


def lucas_nplus1_survivor(m: int, s: int):
    """If q = 2m*3^s - 1 is prime, return a Lucas n+1 primality certificate; else None.

    There is NO usable n-1 Pocklington route: q - 1 = 2*(m*3^s - 1) is not factored.  But
    q + 1 = 2*m*3^s is completely factored, so the Lucas n+1 test (Brillhart-Lehmer-Selfridge
    1975, Theorem 4) applies: choose one discriminant d with Jacobi(d|n) = -1, and for each
    prime r | n+1 a coprime pair (p,q) with p^2-4q = d such that U(n+1) == 0 (mod n) and
    U((n+1)/r) != 0 (mod n); then n is prime.  The pair may differ from one r to another."""
    q = 2 * m * 3 ** s - 1
    if q % 2 == 0:
        return None
    n1 = q + 1
    fac = factor(n1)
    assert math.prod(r ** e for r, e in fac) == n1
    assert all(is_prime(r) for r, _ in fac)
    assert n1 > q
    primes_r = [r for r, _ in fac]
    for d in LUCAS_DS:
        if (1 - d) % 4 != 0:
            continue
        if jacobi(d, q) != -1:
            continue
        per = {}
        ok = True
        for r in primes_r:
            got = None
            for p0 in range(1, 61):
                if (p0 * p0 - d) % 4:
                    continue
                ql = (p0 * p0 - d) // 4
                if ql == 0 or math.gcd(p0, ql) != 1:
                    continue
                if lucas_u(n1, p0, ql, q) % q != 0:
                    continue
                u = lucas_u(n1 // r, p0, ql, q)
                if u % q == 0:
                    continue
                got = {"lucas_p": p0, "lucas_q": ql, "u_divisor_residue": u}
                break
            if got is None:
                ok = False
                break
            per[str(r)] = got
        if not ok:
            continue
        A = (3 ** 857 - 1) // 2                    # sigma(3^856)
        return {
            "m": m,
            "s": s,
            "q_digits": len(str(q)),
            "q_bits": q.bit_length(),
            "prime_proof": {
                "method": "Lucas n+1 theorem (Brillhart-Lehmer-Selfridge 1975, Theorem 4)",
                "n_plus_1_factorization": [[r, e] for r, e in fac],
                "d": d,
                "jacobi_d_n": jacobi(d, q),
                "per_prime_factor": per,
            },
            "external": (A % q != 0),
            "note": "GENUINE SURVIVOR: q = 2m*3^s-1 is prime (Lucas n+1 certificate); this "
                    "(m,s) is an open Euler-prime candidate branch, not a failure and not "
                    "excluded by this certificate.",
        }
    return None


def find_composite_witness(q: int):
    """Return one rigorous compositeness witness for q: ('fermat', base) or ('miller-rabin', base)."""
    for a in MR_BASES + (41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97):
        if math.gcd(a, q) != 1:
            return ("gcd", a)
        if pow(a, q - 1, q) != 1:
            return ("fermat", a)
    # Miller-Rabin strong witness
    d, r = q - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in MR_BASES + (41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97):
        if math.gcd(a, q) != 1:
            return ("gcd", a)
        x = pow(a, d, q)
        if x == 1 or x == q - 1:
            continue
        weak = True
        for _ in range(r - 1):
            x = x * x % q
            if x == q - 1:
                weak = False
                break
        if weak:
            return ("miller-rabin", a)
    return None


def build_block(m, families_raw, factor_sources, survivors_out):
    fams = []
    for p, order, e, members in families_raw:
        if len(members) < 2:
            continue                     # singleton congruence classes handled by divisors
        assert is_prime(p)
        assert pow(3, order, p) == 1
        for r, _ in factor(order):
            assert pow(3, order // r, p) != 1, ("order not exact", p)
        assert (2 * m * pow(3, e, p) - 1) % p == 0, ("family congruence", m, p, e)
        derived = [s for s in range(LO, HI + 1) if s % order == e]
        assert derived == members, ("member list", m, p, e)
        for s in members:
            q = 2 * m * 3 ** s - 1
            assert q % p == 0 and 1 < p < q
        fams.append({"p": p, "order": order, "e": e, "members": members})
    covered = sorted({s for f in fams for s in f["members"]})
    remaining = [s for s in range(LO, HI + 1) if s not in set(covered)]

    records = []
    surv_here = []
    for s in remaining:
        q = 2 * m * 3 ** s - 1
        assert q % 4 == 1 and 2 < q < BUDGET and q + 1 == 2 * m * 3 ** s
        sv = None
        if pow(2, q - 1, q) == 1:        # possible prime: require a full primality proof
            sv = lucas_nplus1_survivor(m, s)
            if sv is not None:
                surv_here.append(s)
                survivors_out.append(sv)
                continue
        divisor = None
        provenance = None
        for src, dd in factor_sources:
            if s in dd and 1 < dd[s] < q and q % dd[s] == 0:
                divisor, provenance = dd[s], src
                break
        if divisor is not None:
            assert is_prime(divisor) and divisor.bit_length() <= 64, (m, s, divisor)
        wit = find_composite_witness(q)
        assert wit is not None, ("no compositeness witness", m, s)
        kind, base = wit
        assert kind in ("fermat", "miller-rabin", "gcd")
        rec = {
            "s": s,
            "divisor": divisor,
            "divisor_bits": None if divisor is None else divisor.bit_length(),
            "divisor_is_prime": None if divisor is None else True,
            "divisor_provenance": provenance,
            "fermat_base": base if kind == "fermat" else None,
            "mr_witness_base": base if kind == "miller-rabin" else None,
            "gcd_witness_base": base if kind == "gcd" else None,
        }
        records.append(rec)
    block = {
        "m": m,
        "families": fams,
        "family_covered": covered,
        "remaining": remaining,
        "records": records,
        "survivors": surv_here,
        "counts": {
            "indices": HI - LO + 1,
            "family_covered": len(covered),
            "remaining": len(remaining),
            "records": len(records),
            "survivors": len(surv_here),
        },
    }
    assert len(covered) + len(remaining) == 177
    assert len(records) + len(surv_here) == len(remaining)
    return block


def read_factor_file(path):
    raw = open(path, "rb").read()
    txt = None
    for enc in ("utf-8", "utf-16"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            pass
    d = {}
    for line in txt.splitlines():
        if line.strip():
            a, b = line.split()
            d[int(a)] = int(b)
    return d


def main() -> int:
    # ---- m = 1 block: reuse the already-verified task-5 family data -----------------
    v1 = json.load(open("certificate.json"))
    assert v1["counts"]["indices"] == 177 and v1["counts"]["family_covered"] == 90
    m1_families = [[f["prime"], f["order_of_3"], f["residue"], f["members"]] for f in v1["families"]]
    local = {int(k): int(v) for k, v in json.load(open("factors_local_sieve.json")).items()}
    hints = {int(k): v for k, v in json.load(open("factors_factordb_hints.json"))["factors"].items()}
    hint_first = {s: fs[0] for s, fs in hints.items()}

    survivors = []
    blocks = {}
    blocks["1"] = build_block(
        1, m1_families,
        [("in-repo segmented sieve, p < 10^9 (discovery only)", local),
         ("factordb API hint, re-divided exactly in-repo", hint_first)],
        survivors)
    assert blocks["1"]["counts"]["family_covered"] == 90
    assert blocks["1"]["counts"]["remaining"] == 87
    assert blocks["1"]["counts"]["survivors"] == 0

    # ---- m = 5, 17 blocks ------------------------------------------------------------
    fb_all = json.load(open("factors_factordb_hints_m5m17.json"))
    for m in (5, 17):
        fam_raw = json.load(open("families_%d.json" % m))
        sources = [("discovery-only in-repo segmented sieve p < 10^9 for q=2*%d*3^s-1" % m,
                    read_factor_file("factors_m%d_1e9.txt" % m))]
        fbm = {int(k.split("_")[1]): v for k, v in fb_all.items() if k.startswith("%d_" % m)}
        sources.append(("factordb API hint, re-divided exactly in-repo", fbm))
        blocks[str(m)] = build_block(m, fam_raw, sources, survivors)

    survivors_sorted = sorted(survivors, key=lambda r: (r["m"], r["s"]))
    total = {
        "multipliers": len(MULTIPLIERS),
        "indices": 177 * len(MULTIPLIERS),
        "family_covered": sum(b["counts"]["family_covered"] for b in blocks.values()),
        "remaining": sum(b["counts"]["remaining"] for b in blocks.values()),
        "records": sum(b["counts"]["records"] for b in blocks.values()),
        "survivors": len(survivors_sorted),
    }
    assert total["family_covered"] + total["remaining"] == total["indices"]
    assert total["records"] + total["survivors"] == total["remaining"]

    for b in blocks.values():
        for r in b["records"]:
            assert r["divisor"] is not None or r["fermat_base"] is not None or \
                r["mr_witness_base"] is not None or r["gcd_witness_base"] is not None

    cert = {
        "schema": "opn-root3-856-e3-alpha1-multiplier-window-cert",
        "version": 2,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "statement": (
            "For the canonical root (3,856) (3^856 || N, N odd perfect, N <= 10^2400, banned "
            "7,11,13,19,31) in the E3 domain (external Euler prime q, alpha = 1), for each "
            "multiplier m in {1,5,17} and each depth 680 <= s = v3(q+1) <= 856, the only possible "
            "Euler prime is q = 2*m*3^s - 1.  m=1 and m=5: composite for all 177 depths (those "
            "multipliers are removed from this window).  m=17: 176 depths composite, and "
            "(m,s)=(17,827) gives the prime q = 34*3^827 - 1, a GENUINE SURVIVOR that remains an "
            "open Euler-prime branch.  This does NOT close (3,856) and does NOT close any shard."
        ),
        "scope": {
            "root_prime": 3,
            "root_exponent": 856,
            "euler_role": "external Euler prime, alpha = 1",
            "multipliers": list(MULTIPLIERS),
            "s_lo": LO,
            "s_hi": HI,
            "window_size": 177,
            "N_max": "10^2400",
            "integer": "q_{m,s} = 2*m*3^s - 1 (candidate Euler prime; m odd, gcd(m,6)=1)",
            "derivation": (
                "q+1 = 2*3^s*m with m odd, gcd(m,6)=1, so for fixed m the only candidate Euler "
                "prime at depth s is q = 2*m*3^s - 1.  The window 680 <= s <= 856 is the theory "
                "input of MultiplierWindows.md / VerificationPlan.md item 2 (s <= 856 from "
                "v3(sigma(N)) = v3(2N) = 856; s >= 680 from the Proof856 / Proof856Prefix "
                "source-role size bounds) and is independent of m."
            ),
            "conclusion": (
                "m = 1: all 177 composite (window removed). m = 5: all 177 composite (removed). "
                "m = 17: 176 composite, 1 prime SURVIVOR at s = 827, which stays OPEN. "
                "Conditional only on the cited theory window."
            ),
        },
        "blocks": blocks,
        "survivors": survivors_sorted,
        "counts_total": total,
    }
    with open("certificate_m1_m5_m17.json", "w") as fh:
        json.dump(cert, fh, indent=1)
        fh.write("\n")
    print("wrote certificate_m1_m5_m17.json")
    for m in MULTIPLIERS:
        b = blocks[str(m)]
        print(" m=%2d: family_covered %3d, remaining %3d, records %3d, survivors %d"
              % (m, b["counts"]["family_covered"], b["counts"]["remaining"],
                 b["counts"]["records"], b["counts"]["survivors"]))
    print(" totals:", total)
    print(" survivors:", [(r["m"], r["s"], r["q_digits"], "external=" + str(r["external"]))
                          for r in survivors_sorted])
    return 0


if __name__ == "__main__":
    sys.exit(main())
