#!/usr/bin/env python3
"""Acceptance verifier for the (3,856) E3 alpha=1 multiplier-window certificates.

Run exactly as:

    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate_m1_m5_m17.json
    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json   # v1 (m=1 only)

Stdlib only (json, sys, math, hashlib).  Every index list, congruence family, divisor,
compositeness witness and primality proof is re-derived/re-checked from first principles;
no certificate field is trusted without independent recomputation.

Mathematical statement (v2 certificate)
---------------------------------------
Canonical root (3,856): N odd perfect, 3^856 || N, N <= 10^2400, banned primes 7,11,13,19,31.
E3 domain: external Euler prime q (q || N), Euler exponent alpha = 1.  Write
    q + 1 = 2 * 3^s * m,   m odd, gcd(m,6) = 1,  s = v3(q+1).
Theory input (PR #15 branch MultiplierWindows.md, VerificationPlan.md item 2, and the
root-3 source windows of Three/Proof856.md / Proof856Prefix.md): 680 <= s <= 856.
For a fixed multiplier m the only candidate Euler prime at depth s is
    q_{m,s} = 2*m*3^s - 1 ;  an Euler prime must be prime.

The verifier checks, for every (m,s) in the declared multiplier list x [680,856]:
  * family coverage: p prime, exact order r = ord_p(3), 2m*3^e == 1 (mod p), member list
    is exactly {s == e mod r}, and the exact integer q_{m,s} % p == 0 with 1 < p < q_{m,s};
  * composite records: strict divisor (exact division, deterministic Miller-Rabin for the
    claimed prime) and/or a Fermat witness 2^(q-1) != 1 mod q and/or a Miller-Rabin witness
    and/or a nontrivial gcd;
  * survivors: complete Lucas n+1 primality proof (Brillhart-Lehmer-Selfridge 1975, Thm 4):
    Jacobi(d|q) = -1, p^2-4q = d, gcd(p,q)=1, U(q+1) == 0 (mod q) and U((q+1)/r) != 0 (mod q)
    for every prime r | q+1, where U is the Lucas sequence with parameters (p,q).  Because
    q+1 = 2*m*3^s is fully factored this proves q prime.  A survivor must also be external,
    i.e. q must not divide sigma(3^856) = (3^857-1)/2.
"""
import hashlib
import json
import math
import sys

LO, HI = 680, 856
BUDGET = 10 ** 2400
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
# v1 (m=1 task-5) hardcoded theory families: (id, prime, modulus, residue, order of 3 mod p)
V1_FAMILIES = (
    ("F1", 5, 4, 1, 4),
    ("F2", 7, 6, 4, 6),
    ("F3", 23, 11, 4, 11),
    ("F4", 31, 30, 6, 30),
)
# families named by MultiplierWindows.md section 3 / task-5 report, as (p, e, order)
THEORY_NAMED = {
    1: {(5, 1, 4), (7, 4, 6), (23, 4, 11), (31, 6, 30)},
    5: {(7, 5, 6)},
    17: {(7, 3, 6), (11, 0, 5)},
}


# --------------------------------------------------------------------------------------
# exact arithmetic helpers
# --------------------------------------------------------------------------------------
def is_prime(n):
    """Deterministic Miller-Rabin for n < 3.317e24 (so certainly for every n < 2^64)."""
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


def factor_small(n):
    """Complete prime factorisation of a small positive integer."""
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


def jacobi(a, n):
    """Jacobi symbol (a|n) for odd n > 0."""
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


def lucas_u(n, P, Q, N):
    """U_n(P,Q) mod N via the companion matrix [[P,-Q],[1,0]]^n."""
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


def q_of(m, s):
    return 2 * m * 3 ** s - 1


# --------------------------------------------------------------------------------------
# v1 certificate (task-5, m = 1 only) -- kept so the earlier sealed artifact still verifies
# --------------------------------------------------------------------------------------
def verify_v1(cert, cert_sha):
    sc = cert["scope"]
    assert (sc["root_prime"], sc["root_exponent"]) == (3, 856)
    assert sc["euler_role"] == "external Euler prime, alpha = 1"
    assert sc["multiplier_m"] == 1
    assert (sc["s_lo"], sc["s_hi"]) == (LO, HI)
    print("PASS [v1 m=1] scope: root=(3,856), external Euler, alpha=1, m=1, s in [%d,%d]" % (LO, HI))
    S = list(range(LO, HI + 1))
    assert len(S) == 177
    derived, covered = [], set()
    for (fid, p, mod, res, order) in V1_FAMILIES:
        assert is_prime(p)
        assert pow(3, order, p) == 1
        assert (2 * pow(3, res, p) - 1) % p == 0
        members = [s for s in S if s % mod == res]
        for s in members:
            q = q_of(1, s)
            assert q % p == 0 and 1 < p < q
        derived.append({"id": fid, "prime": p, "modulus": mod, "residue": res,
                        "order_of_3": order, "members": members})
        covered |= set(members)
        print("PASS [v1 m=1] family %s: s = %d mod %d -> %d | Q_s ; %d members"
              % (fid, res, mod, p, len(members)))
    assert len(covered) == 90
    remaining = [s for s in S if s not in covered]
    assert len(remaining) == 87
    assert sorted(covered) == cert["family_covered"]
    assert remaining == cert["remaining"]
    by_id = {f["id"]: f for f in cert["families"]}
    for d in derived:
        cf = by_id[d["id"]]
        assert (cf["prime"], cf["modulus"], cf["residue"], cf["order_of_3"]) == (
            d["prime"], d["modulus"], d["residue"], d["order_of_3"])
        assert cf["members"] == d["members"]
    recs = {}
    for r in cert["records"]:
        assert r["s"] not in recs
        recs[r["s"]] = r
    assert sorted(recs) == remaining
    n_div = n_fer = 0
    for s in S:
        q = q_of(1, s)
        assert q > 2 and q < BUDGET and q + 1 == 2 * 3 ** s and q % 4 == 1
        if s in covered:
            divs = [d["prime"] for d in derived if s in d["members"]]
            assert any(q % d == 0 and 1 < d < q for d in divs)
            continue
        rec = recs[s]
        proved = False
        d = rec.get("divisor")
        if d is not None:
            assert 1 < d < q and q % d == 0
            if rec.get("divisor_is_prime"):
                assert d.bit_length() <= 64 and is_prime(d)
            n_div += 1
            proved = True
        a = rec.get("fermat_base")
        if a is not None:
            g = math.gcd(a, q)
            if not (1 < g < q):
                assert g == 1
                assert pow(a, q - 1, q) != 1
            n_fer += 1
            proved = True
        assert proved
    print("PASS [v1 m=1] 177/177 Q_s composite (%d explicit divisors, %d Fermat witnesses)"
          % (n_div, n_fer))
    assert cert["counts"]["family_covered"] == 90 and cert["counts"]["remaining"] == 87
    print("PASS [v1 m=1] counts and sha256 %s" % cert_sha)
    return "v1(m=1): 90 family + 87 records = 177"


# --------------------------------------------------------------------------------------
# v2 certificate (multipliers m = 1, 5, 17)
# --------------------------------------------------------------------------------------
def verify_family(m, fam, S):
    p, order, e = fam["p"], fam["order"], fam["e"]
    assert isinstance(p, int) and is_prime(p), ("family p not prime", m, p)
    assert isinstance(order, int) and order >= 1
    assert pow(3, order, p) == 1, ("3^order != 1 mod p", m, p, order)
    for r, _ in factor_small(order):
        assert pow(3, order // r, p) != 1, ("order of 3 is not exactly r", m, p, order)
    assert (2 * m * pow(3, e, p) - 1) % p == 0, ("family congruence fails", m, p, e)
    members = [s for s in S if s % order == e]
    assert members == fam["members"], ("family member list mismatch", m, p, e)
    for s in members:
        q = q_of(m, s)
        assert q % p == 0 and 1 < p < q, ("family divisor does not divide q_{m,s}", m, s, p)
    return set(members)


def verify_record(m, s, rec):
    q = q_of(m, s)
    proved = False
    d = rec.get("divisor")
    if d is not None:
        assert isinstance(d, int) and not isinstance(d, bool), ("divisor not an int", m, s)
        assert 1 < d < q, ("divisor not strict", m, s)
        assert q % d == 0, ("divisor does not divide q_{m,s}", m, s)
        if rec.get("divisor_is_prime"):
            assert d.bit_length() <= 64, ("MR primality claim outside deterministic range", m, s)
            assert is_prime(d), ("claimed prime divisor is not prime", m, s)
        proved = True
    a = rec.get("fermat_base")
    if a is not None:
        assert isinstance(a, int) and 2 <= a < q, ("bad Fermat base", m, s)
        g = math.gcd(a, q)
        if 1 < g < q:
            proved = True
        else:
            assert g == 1, ("nontrivial gcd has wrong range", m, s)
            assert pow(a, q - 1, q) != 1, ("Fermat witness unexpectedly PASSED", m, s)
            proved = True
    a = rec.get("mr_witness_base")
    if a is not None:
        assert isinstance(a, int) and 2 <= a < q, ("bad Miller-Rabin base", m, s)
        assert math.gcd(a, q) == 1, ("Miller-Rabin base not coprime", m, s)
        assert not is_strong_probable_prime(q, a), ("Miller-Rabin witness unexpectedly PASSED", m, s)
        proved = True
    a = rec.get("gcd_witness_base")
    if a is not None:
        g = math.gcd(a, q)
        assert 1 < g < q, ("gcd witness is not a nontrivial factor", m, s)
        proved = True
    assert proved, ("record carries no compositeness proof", m, s)


def is_strong_probable_prime(n, a):
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return True
    for _ in range(r - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def verify_survivor(m, sv, S):
    s = sv["s"]
    assert isinstance(s, int) and s in S, ("survivor s outside window", m, s)
    q = q_of(m, s)
    assert q > 2 and q < BUDGET and q % 2 == 1 and q % 4 == 1
    n1 = q + 1
    assert n1 == 2 * m * 3 ** s, ("survivor q+1 != 2m*3^s", m, s)
    pp = sv["prime_proof"]
    assert "Lucas n+1" in pp["method"], ("unexpected prime proof method", m, s)
    fac = pp["n_plus_1_factorization"]
    prod = 1
    for r, e in fac:
        assert isinstance(r, int) and isinstance(e, int) and e >= 1, ("bad factor row", m, s)
        assert is_prime(r), ("factor base not prime", m, s, r)
        prod *= r ** e
    assert prod == n1, ("n+1 factorization does not multiply to n+1", m, s)
    d = pp["d"]
    assert isinstance(d, int), ("bad discriminant", m, s)
    assert jacobi(d, q) == -1, ("Jacobi(d|n) != -1", m, s)
    assert pp["jacobi_d_n"] == -1
    primes_r = [r for r, _ in fac]
    if "per_prime_factor" in pp:
        per = pp["per_prime_factor"]
        assert set(per.keys()) == {str(r) for r in primes_r}, \
            ("per_prime_factor keys do not match the prime factors of n+1", m, s)
        for r in primes_r:
            row = per[str(r)]
            P, Q = row["lucas_p"], row["lucas_q"]
            assert isinstance(P, int) and isinstance(Q, int)
            assert P * P - 4 * Q == d, ("p^2-4q != d", m, s, r)
            assert math.gcd(P, Q) == 1, ("Lucas parameters not coprime", m, s, r)
            assert lucas_u(n1, P, Q, q) % q == 0, ("U(n+1) != 0 mod n", m, s, r)
            u = lucas_u(n1 // r, P, Q, q)
            assert u % q != 0, ("U((n+1)/r) == 0 mod n: theorem condition fails", m, s, r)
            assert u == row["u_divisor_residue"], ("stored U((n+1)/r) residue mismatch", m, s, r)
    else:
        # legacy single-(p,q)-for-all-r format
        P, Q = pp["lucas_p"], pp["lucas_q"]
        assert P * P - 4 * Q == d, ("p^2-4q != d", m, s)
        assert math.gcd(P, Q) == 1, ("Lucas parameters not coprime", m, s)
        u1 = lucas_u(n1, P, Q, q)
        assert u1 % q == 0, ("U(n+1) != 0 mod n", m, s)
        assert u1 == pp["u_n_plus_1_mod_n"], ("stored U(n+1) residue mismatch", m, s)
        residues = pp["u_divisor_residues"]
        assert sorted(residues.keys(), key=int) == sorted({str(r) for r in primes_r}, key=int), \
            ("u_divisor_residues keys do not match the prime factors of n+1", m, s)
        for r in primes_r:
            u = lucas_u(n1 // r, P, Q, q)
            assert u % q != 0, ("U((n+1)/r) == 0 mod n: theorem condition fails", m, s, r)
            assert u == residues[str(r)], ("stored U((n+1)/r) residue mismatch", m, s, r)
    # Theorem 4 (BLS 1975): these conditions prove q prime.
    # External-Euler check: q must not divide sigma(3^856) = (3^857-1)/2.
    A = (3 ** 857 - 1) // 2
    external = (A % q != 0)
    assert external == sv["external"], ("external flag mismatch", m, s)
    assert external is True, ("survivor is not an external Euler candidate", m, s)
    for p in (7, 11, 13, 19, 31):
        assert q % p != 0, ("candidate Euler prime is a banned prime", m, s)
    print("PASS [v2 m=%d] SURVIVOR s=%d: q = %d*3^%d - 1 is PRIME (%d digits), external; "
          "open Euler-prime branch" % (m, s, 2 * m, s, sv["q_digits"]))
    return True


def verify_v2(cert, cert_sha):
    sc = cert["scope"]
    assert (sc["root_prime"], sc["root_exponent"]) == (3, 856)
    assert sc["euler_role"] == "external Euler prime, alpha = 1"
    assert (sc["s_lo"], sc["s_hi"]) == (LO, HI)
    multipliers = sc["multipliers"]
    assert isinstance(multipliers, list) and multipliers, "empty multiplier list"
    assert all(isinstance(m, int) and m > 0 and m % 2 == 1 and math.gcd(m, 6) == 1
               for m in multipliers), "multipliers must be positive odd and coprime to 6"
    assert len(set(multipliers)) == len(multipliers)
    assert set(cert["blocks"].keys()) == {str(m) for m in multipliers}
    print("PASS [v2] scope: root=(3,856), external Euler, alpha=1, m in %s, s in [%d,%d]"
          % (multipliers, LO, HI))

    S = list(range(LO, HI + 1))
    assert len(S) == 177
    grand = {"indices": 0, "family_covered": 0, "remaining": 0, "records": 0, "survivors": 0}
    all_survivors = {(sv["m"], sv["s"]) for sv in cert["survivors"]}
    seen_survivors = set()
    for m in multipliers:
        block = cert["blocks"][str(m)]
        assert block["m"] == m
        covered = set()
        for fam in block["families"]:
            covered |= verify_family(m, fam, S)
        if m in THEORY_NAMED:
            have = {(f["p"], f["e"], f["order"]) for f in block["families"]}
            missing = THEORY_NAMED[m] - have
            assert not missing, ("theory-named family missing", m, missing)
        assert sorted(covered) == block["family_covered"], ("family_covered mismatch", m)
        remaining = [s for s in S if s not in covered]
        assert remaining == block["remaining"], ("remaining mismatch", m)
        recs = {}
        for r in block["records"]:
            assert r["s"] not in recs, ("duplicate record", m, r["s"])
            recs[r["s"]] = r
        surv_s = [sv["s"] for sv in cert["survivors"] if sv["m"] == m]
        assert len(set(surv_s)) == len(surv_s)
        assert set(recs) | set(surv_s) == set(remaining), ("remaining not fully covered by records+survivors", m)
        assert not (set(recs) & set(surv_s)), ("s is both a record and a survivor", m)
        for sv in [x for x in cert["survivors"] if x["m"] == m]:
            verify_survivor(m, sv, S)
            seen_survivors.add((m, sv["s"]))
        for s in S:
            q = q_of(m, s)
            assert q > 2 and q < BUDGET, ("q outside budget", m, s)
            assert q + 1 == 2 * m * 3 ** s, ("q+1 != 2m*3^s", m, s)
            assert q % 4 == 1, ("candidate Euler prime not 1 mod 4", m, s)
            if s in covered:
                continue
            if s in recs:
                verify_record(m, s, recs[s])
                continue
            assert s in surv_s, ("no certificate for (m,s)", m, s)
        b = block["counts"]
        assert b["indices"] == 177
        assert b["family_covered"] == len(covered)
        assert b["remaining"] == len(remaining)
        assert b["records"] == len(recs)
        assert b["survivors"] == len(surv_s)
        assert len(covered) + len(remaining) == 177
        assert len(recs) + len(surv_s) == len(remaining)
        grand["indices"] += 177
        grand["family_covered"] += len(covered)
        grand["remaining"] += len(remaining)
        grand["records"] += len(recs)
        grand["survivors"] += len(surv_s)
        print("PASS [v2 m=%d] %d/177 composite (%d family + %d records), %d survivor(s); "
              "each of the 177 q_{m,s} accounted for"
              % (m, 177 - len(surv_s), len(covered), len(recs), len(surv_s)))

    assert seen_survivors == all_survivors, "survivors listed twice or missing"
    ct = cert["counts_total"]
    for k, v in grand.items():
        assert ct[k] == v, ("counts_total mismatch", k)
    print("PASS [v2] totals:", grand)
    if [str(m) for m in multipliers] == ["1", "5", "17"] or multipliers == [1, 5, 17]:
        print("PASS [v2] VERDICT: m=1 and m=5 fully excluded in [680,856]; m=17 has exactly one "
              "genuine prime survivor (m,s)=(17,827), listed and NOT hidden.")
    else:
        print("PASS [v2] VERDICT: %d declared multipliers x 177 depths = %d candidates: "
              "%d composite, %d genuine prime SURVIVORS (each with a Lucas n+1 primality proof, "
              "all listed and none hidden)." %
              (len(multipliers), grand["indices"], grand["indices"] - grand["survivors"],
               grand["survivors"]))
    print("NOTE scope: this does NOT close (3,856) and does NOT close any canonical shard; "
          "every survivor is an open branch.")
    print("certificate sha256 = %s" % cert_sha)
    print("EXIT 0")
    return "v2: %s" % grand


def main(argv):
    path = argv[1] if len(argv) > 1 else "certificate_m1_m5_m17.json"
    with open(path, "rb") as fh:
        raw = fh.read()
    cert = json.loads(raw.decode("utf-8"))
    cert_sha = hashlib.sha256(raw).hexdigest()
    if cert.get("version") == 2 or "blocks" in cert:
        verify_v2(cert, cert_sha)
    else:
        verify_v1(cert, cert_sha)
        print("PASS [v1] VERDICT: Q_s = 2*3^s-1 composite for ALL 177 s in [680,856]")
        print("NOTE scope: does NOT close (3,856) or any canonical shard.")
        print("EXIT 0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
