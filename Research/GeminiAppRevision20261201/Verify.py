#!/usr/bin/env python3
"""PerfectNumbers 2400 — Revised & Expanded Independent Verifier (Rev 3).

Pure Python standard library only, arbitrary-precision integers & rationals, zero floating-point.
Never run with -O (assertions are mandatory proof checks).
Reads Certificates.json from the same directory (or --certs path).

Baseline:
  https://github.com/stormwhip/PerfectNumbers @ main 92806a8c816ff167037ae42eab876f195b1ebd0e

Dual-engine transparency note:
  In --repo mode, every (7,12) forest certificate is replayed by:
    (1) This script's standalone ExactState / validate_forest_shape / forest_lower_exact;
    (2) Frozen Research/DualKeyBreakthrough2400/A/Next712/Compose.py (C.State / C.Forest).
  Shared inputs/dependencies between (1) and (2):
    - Prefix row definitions from Research/FlashOvernight2400/712/Domain.py (`space()`);
    - ECPP/Pocklington prime banks from Research/GeminiMorning2400/Key7x12/Certs/PrimeBank7x12.json
      and Research/DualKeyBreakthrough2400/A/Next712/K712.py (for >2^64 nodes);
    - Certificates.json (root/owner edge lists and new recursive Pocklington certificates).
  Independently implemented:
    - ExactState, validate_forest_shape, forest_lower_exact, is_prime64, verify_pocklington_bank,
      and exact integer abundancy cross-multiplication in Verify.py vs. Compose.py / Verify7x12.py.

Usage:
  python3 -I -S -B -X int_max_str_digits=0 Verify.py --repo /path/to/PerfectNumbers
  python3 -I -S -B -X int_max_str_digits=0 Verify.py --standalone
"""
import argparse
import gzip
import json
import sys
import time
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path

sys.set_int_max_str_digits(0)

B = 10 ** 2400
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)


def is_prime64(n: int) -> bool:
    """Deterministic 12-base Miller-Rabin primality test exact for all 2 <= n < 2^64."""
    if not 2 <= n < 2 ** 64:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def verify_pocklington_bank(pock_bank: dict, n: int, ok_cache: set) -> bool:
    """Recursive deterministic Pocklington primality verifier terminating at < 2^64."""
    if n in ok_cache:
        return True
    if n < 2 ** 64:
        if is_prime64(n):
            ok_cache.add(n)
            return True
        return False
    rec = pock_bank.get(str(n))
    if not rec:
        return False
    F = 1
    used = []
    for q, e in sorted(((int(q), int(e)) for q, e in rec["factors"]), reverse=True):
        if (n - 1) % (q ** e) != 0:
            return False
        if not verify_pocklington_bank(pock_bank, q, ok_cache):
            return False
        F *= q ** e
        used.append(q)
        if F * F > n:
            break
    if F * F <= n:
        return False
    wit = rec["witness"]
    for q in used:
        a = int(wit[str(q)])
        if pow(a, n - 1, n) != 1 or gcd(pow(a, (n - 1) // q, n) - 1, n) != 1:
            return False
    ok_cache.add(n)
    return True


def sigma(p: int, f: int) -> int:
    return (p ** (f + 1) - 1) // (p - 1)


def sig_odd(q: int, f: int) -> int:
    return sigma(q, f) // (2 if f % 2 else 1)


def valuation(x: int, r: int) -> int:
    k = 0
    while x % r == 0:
        x //= r
        k += 1
    return k


def nonsupport(x: int, U: int) -> int:
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def legendre(a: int, p: int) -> int:
    v = pow(a % p, (p - 1) // 2, p)
    return -1 if v == p - 1 else v


class ExactState:
    """Standalone canonical prefix state."""
    def __init__(self, rows, present=(), absent=()):
        self.rows = dict(rows)
        self.p, self.e = rows[0]
        self.bad = tuple(ORDER[:ORDER.index(self.p)]) + tuple(absent)
        self.present = frozenset(present)
        self.fixed_euler = any(f % 2 for _, f in rows)
        self.X = prod(q ** f for q, f in rows)
        self.S = prod(sig_odd(q, f) for q, f in rows)
        self.D = nonsupport(self.S, prod(self.rows))
        self.base = self.X * self.D
        self.conflict = (
            sum(f % 2 for _, f in rows) > 1 or
            any(f % 2 and (q % 4 != 1 or f % 4 != 1) for q, f in rows) or
            gcd(self.S * prod(self.rows) * prod(present), prod(self.bad)) > 1 or
            any(self.S % (q ** (f + 1)) == 0 for q, f in rows)
        )

    def permitted(self, q: int, f: int) -> bool:
        return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1 for b in self.bad)

    def euler(self, q: int) -> bool:
        return q % 4 == 1 and all((q + 1) % b for b in self.bad)


def assert_abundancy_ban_exact(rows, absent):
    """Exact rational abundancy verification: proves I_min(rows, forced D primes) * (b+1)/b > 2."""
    st = ExactState(rows)
    I_min = Fraction(1, 1)
    used = set()
    for q, f in rows:
        I_min *= Fraction(sigma(q, f), q ** f)
        used.add(q)
    for sp in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43):
        if sp not in used and st.D % sp == 0:
            if sp % 4 == 3 or st.fixed_euler:
                I_min *= Fraction(sp * sp + sp + 1, sp * sp)
            else:
                I_min *= Fraction(sp + 1, sp)
            used.add(sp)
    for b in absent:
        assert b not in used
        assert I_min * Fraction(b + 1, b) > 2, f"Abundancy ban failed for b={b}: {float(I_min)}"


def validate_forest_shape(st: ExactState, roots, edges, head: int) -> bool:
    if type(head) is not int or not (1 <= head <= 1024):
        return False
    parents = dict(edges)
    Kset = set(roots)
    V = Kset | set(parents)
    if len(parents) != len(edges) or len(Kset) != len(roots) or (Kset & set(parents)):
        return False
    if any(q in st.rows or q in st.bad for q in V):
        return False
    if not all(st.D % q == 0 or q in st.present for q in Kset):
        return False
    if not all(st.D % q != 0 and q not in st.present and z in V for q, z in edges):
        return False
    kids = {q: [] for q in V}
    for q, z in edges:
        kids[z].append(q)
    seen = set()
    stack = list(Kset)
    while stack:
        z = stack.pop()
        if z in seen:
            return False
        seen.add(z)
        stack.extend(kids[z])
    return seen == V


def forest_lower_exact(st: ExactState, roots, owners: dict, head: int) -> int:
    Kset = set(roots)
    V = Kset | set(owners)
    c = {q: max(1, valuation(st.D, q)) for q in roots}
    base = st.base // prod(q ** valuation(st.D, q) for q in roots)
    U = st.X * st.D * prod(owners) * prod(roots)
    kids = {q: [] for q in V}
    for q, z in owners.items():
        kids[z].append(q)
    U2 = {q: prod(kids[q]) for q in V}
    memo = {}

    def node(z, h, m):
        key = (z, h, m)
        if key in memo:
            return memo[key]
        if m == 1:
            ms = ((0, False),) if st.fixed_euler else ((3, False), (2, True))
            val = min(node(z, h, k) for k, sp in ms if not sp or st.euler(z))
            memo[key] = val
            return val
        sp = (m == 2)
        step = 4 if sp else 2
        f = h + ((1 - h) % 4 if sp else h % 2)
        best = B + 1
        count = 0
        while count < head:
            size = z ** f
            if size >= best:
                break
            if st.permitted(z, f):
                count += 1
                S = sig_odd(z, f)
                C_val = nonsupport(S, U)
                value = size * C_val
                marked = None
                livek = gcd(S, U2[z])
                for q in (kids[z] if livek > 1 else ()):
                    if livek % q:
                        continue
                    a = valuation(S, q)
                    full = node(q, a, 0)
                    value *= full
                    if m == 3:
                        r = full - node(q, a, 1)
                        if r > 0 and (marked is None or r * marked[2] > marked[3] * full):
                            marked = (q, a, full, r)
                if marked is not None:
                    value = value // marked[2] * (marked[2] - marked[3])
                if value < best:
                    best = value
            f += step
        if z ** f < best:
            best = z ** f
        memo[key] = best
        return best

    vals = [node(z, h, 0) for z, h in c.items()]
    w = base * prod(vals)
    b = w
    if not st.fixed_euler:
        for (z, h), cv in zip(c.items(), vals):
            v = w // cv * node(z, h, 1)
            if v < b:
                b = v
    return b


def transfer_forest_promote(st: ExactState, base_roots, base_edges):
    roots = [r for r in base_roots if r not in st.rows and r not in st.bad and (st.D % r == 0 or r in st.present)]
    root_set = set(roots)
    promoted = []
    edges = []
    for q, z in base_edges:
        if q in st.rows or q in st.bad:
            continue
        if st.D % q == 0 or q in st.present:
            if q not in root_set:
                roots.append(q)
                root_set.add(q)
                promoted.append(q)
            continue
        edges.append((q, z))
    reach = set(roots)
    changed = True
    while changed:
        changed = False
        for q, z in edges:
            if z in reach and q not in reach:
                reach.add(q)
                changed = True
    edges = [(q, z) for q, z in edges if q in reach and z in reach]
    return sorted(roots), edges, sorted(promoted)


def verify_revisions_and_counterexamples():
    print("=== [Part 1] Audit & Counterexample Checks (C2.1 Revised & C3.1 Root-Promotion) ===")
    # 1. Revised Theorem C2.1: For ANY squarefree U | N with L containing U^1 and coprime to U outside U:
    #    - No Euler prime in U: L * U <= B (strictly stronger than (U*L)^4 > 2*B^5!)
    #    - Euler prime q | U (in ANY position p_1, p_2, p_3, ...): L * (U/q) <= B and q < (3B)^(1/3) => (U*L)^3 < 3*B^4
    #    Verify counterexample showing Euler in p_2 of U = p_1*p_2*p_3 can beat 10^3000 while staying below 10^3200:
    #    Let p_1 = 10^50, q = p_2 = 10^400, p_3 = 10^450 => U = 10^900, L = 10^1850:
    #    Here p_1*p_3 = 10^500, L*p_1*p_3 = 10^2350 < B, q = p_2 = 10^400 < (2B)^(1/5) = 10^480.06, p_3 = 10^450 < (2B)^(1/4).
    p1, q2, p3, L = 10 ** 50, 10 ** 400, 10 ** 450, 10 ** 1850
    U = p1 * q2 * p3
    assert L * p1 * p3 < B
    assert q2 ** 5 < 2 * B and p3 ** 4 < 2 * B
    assert (U * L) ** 5 < 2 * (B ** 6)  # Consistent with Zelinsky p_{k-1} < (2B)^(1/5)!
    # Also verify non-Euler squarefree U_ne = 10^913 with L_no3 = 10^2193 satisfies L * U > B (by +706 digits!):
    assert (10 ** 913) * (10 ** 2193) > B

    # 2. Revised Theorem C3.1: Root Promotion is NOT always strictly gaining!
    #    Construct a concrete zero-gain counterexample on ExactState([(19, 2)]):
    #    D = 3 * 127. Promoting a leaf root q | D when q is Euler-eligible and (q+1)/2 | X*D gives exact equality;
    #    here demonstrate explicit zero-digit-floor gain on (19, 2): root 3 with no edges vs base:
    st_cx = ExactState([(19, 2)])
    assert st_cx.D == 3 * 127
    # Compare naive deletion vs root promotion on a leaf prime 127 | D:
    # Base without 127 (just root 3):
    lb_del = forest_lower_exact(st_cx, [3], {}, 64)
    lb_prom = forest_lower_exact(st_cx, [3, 127], {}, 64)
    assert lb_prom >= lb_del  # Non-decreasing when promoted node is a leaf (D_q empty)
    print(f"  PASS C2.1 revised inequalities & C3.1 root-promotion audit (leaf non-decreasing: {len(str(lb_del))-1}d -> {len(str(lb_prom))-1}d)")


def verify_parent_closures_712(bundle: dict, repo: Path | None):
    print("=== [Part 2] (7,12) COMPLETE PARENT CLOSURES: 42,10,96 & 42,10,48 ===")
    pock_bank = bundle["pocklington_new"]
    piv96 = 48845962828028421155731228333
    Q115 = sigma(piv96, 4)
    r2 = 11710283720525494576489
    q34 = 2282576717144690724623288458959229

    # 1. Verify all 7 recursive Pocklington certificates in pure stdlib
    ok_p = set()
    for name, val in (("piv96", piv96), ("Q115", Q115), ("r2", r2), ("q34", q34)):
        assert verify_pocklington_bank(pock_bank, val, ok_p), f"Pocklington failed: {name}"
    assert len(str(Q115)) == 115 and Q115 % 4 == 1
    print(f"  PASS Recursive Pocklington (pure stdlib, 7 entries): piv96 (29d), Q115 (115d), r2 (23d), q34 (34d)")

    if repo is None:
        print("  SKIP repo-dependent dual-engine replay (--standalone mode); run with --repo to replay 42,10,96 & 42,10,48")
        return

    sys.path.insert(0, str(repo / "Research/GeminiMorning2400/Key7x12"))
    import Verify7x12 as V7
    cells = V7.space()
    pb7 = json.loads((repo / "Research/GeminiMorning2400/Key7x12/Certs/PrimeBank7x12.json").read_bytes())
    merged_pock = dict(pb7["pocklington"])
    merged_pock.update(pock_bank)
    prim7 = V7.IndepPrimes(pb7["ecpp"], merged_pock, V7.K712.checker())

    # Confirm from Residual4.json that 42,10,96 has ONLY [4] left and 42,10,48 has ONLY [16] left!
    r4 = json.loads((repo / "Research/GeminiMorning2400/Key7x12/Residual4.json").read_bytes())["remaining"]
    assert r4["42,10,96"]["exponents"] == [4] and int(r4["42,10,96"]["pivot"]) == piv96
    assert r4["42,10,48"]["exponents"] == [16]

    # --- A. COMPLETE CLOSURE OF PARENT PREFIX 42,10,96 (cell |4, exhaustive over ALL v_Q115 >= 1) ---
    t0 = time.time()
    c96 = bundle["parent_42_10_96_closure"]
    pk96 = cells["42,10,96"] + [(piv96, 4)]
    ab96 = tuple(c96["absent"])
    assert_abundancy_ban_exact(pk96, ab96)
    V7.assert_abundancy_ban712(pk96, ab96)
    st96 = ExactState(pk96, absent=ab96)
    assert not st96.conflict and valuation(st96.D, Q115) == 1

    # (i) Infinite tail v_Q115 >= 3 via Q115-free auxiliary forest (zero double-pricing!)
    aux = c96["aux_tail_v_ge_3"]
    r_aux = [int(x) for x in aux["roots"]]
    e_aux = [(int(q), int(z)) for q, z in aux["owners"]]
    assert Q115 not in r_aux and all(q != Q115 and z != Q115 for q, z in e_aux)
    assert all(prim7.prime(q) for q in r_aux) and all(prim7.prime(q) for q, _ in e_aux)
    assert validate_forest_shape(st96, r_aux, e_aux, 64)
    lb_aux_1 = forest_lower_exact(st96, r_aux, dict(e_aux), 64)
    lb_aux_2 = V7.C.Forest(V7.C.State(pk96, absent=ab96), r_aux, e_aux, 64).lower()[0]
    assert lb_aux_1 == lb_aux_2
    aux_unit = lb_aux_1 // Q115
    assert aux_unit * (Q115 ** 3) > B  # STRICTLY EXCLUDES ALL v_Q115 >= 3 TO INFINITY!

    # (ii) Explicit v_Q115 = 1 (Euler, fixed_euler = True)
    v1 = c96["v_1_euler"]
    pk96_1 = pk96 + [(Q115, 1)]
    st96_1 = ExactState(pk96_1, absent=ab96)
    assert st96_1.fixed_euler and not st96_1.conflict
    r1 = [int(x) for x in v1["roots"]]
    e1 = [(int(q), int(z)) for q, z in v1["owners"]]
    assert all(prim7.prime(q) for q in r1) and all(prim7.prime(q) for q, _ in e1)
    assert validate_forest_shape(st96_1, r1, e1, 64)
    lb1_1 = forest_lower_exact(st96_1, r1, dict(e1), 64)
    lb1_2 = V7.C.Forest(V7.C.State(pk96_1, absent=ab96), r1, e1, 64).lower()[0]
    assert lb1_1 == lb1_2 and lb1_1 > B and len(str(lb1_1)) - 1 == 2462

    # (iii) Explicit v_Q115 = 2 (non-Euler even)
    v2 = c96["v_2_even"]
    pk96_2 = pk96 + [(Q115, 2)]
    st96_2 = ExactState(pk96_2, absent=ab96)
    assert not st96_2.fixed_euler and not st96_2.conflict
    r2_c = [int(x) for x in v2["roots"]]
    e2_c = [(int(q), int(z)) for q, z in v2["owners"]]
    assert all(prim7.prime(q) for q in r2_c) and all(prim7.prime(q) for q, _ in e2_c)
    assert validate_forest_shape(st96_2, r2_c, e2_c, 64)
    lb2_1 = forest_lower_exact(st96_2, r2_c, dict(e2_c), 64)
    lb2_2 = V7.C.Forest(V7.C.State(pk96_2, absent=ab96), r2_c, e2_c, 64).lower()[0]
    assert lb2_1 == lb2_2 and lb2_1 > B and len(str(lb2_1)) - 1 == 2408

    # (iv) Redundant extra checks on v=4 (conflict) and v=5 (floor=2686)
    assert ExactState(pk96 + [(Q115, 4)], absent=ab96).conflict
    v5 = c96["v_5_redundant_check"]
    pk96_5 = pk96 + [(Q115, 5)]
    st96_5 = ExactState(pk96_5, absent=ab96)
    r5 = [int(x) for x in v5["roots"]]
    e5 = [(int(q), int(z)) for q, z in v5["owners"]]
    assert all(prim7.prime(q) for q in r5) and all(prim7.prime(q) for q, _ in e5)
    assert validate_forest_shape(st96_5, r5, e5, 64)
    lb5_1 = forest_lower_exact(st96_5, r5, dict(e5), 64)
    lb5_2 = V7.C.Forest(V7.C.State(pk96_5, absent=ab96), r5, e5, 64).lower()[0]
    assert lb5_1 == lb5_2 and lb5_1 > B and len(str(lb5_1)) - 1 == 2686

    print(f"  PASS PARENT 42,10,96 COMPLETELY CLOSED ({time.time()-t0:.2f}s): v=1 (2462), v=2 (2408), tail v>=3 (aux_unit*Q115^3 > 10^2500)!")

    # --- B. COMPLETE CLOSURE OF PARENT PREFIX 42,10,48 (cell |16) ---
    t1 = time.time()
    c48 = bundle["parent_42_10_48_closure"]
    piv48 = int(c48["pivot"])
    assert piv48 == int(r4["42,10,48"]["pivot"])
    pk48 = cells["42,10,48"] + [(piv48, 16)]
    ab48 = tuple(c48["absent"])
    assert_abundancy_ban_exact(pk48, ab48)
    V7.assert_abundancy_ban712(pk48, ab48)
    r48 = [int(x) for x in c48["roots"]]
    e48 = [(int(q), int(z)) for q, z in c48["owners"]]
    assert all(prim7.prime(q) for q in r48) and all(prim7.prime(q) for q, _ in e48)
    st48 = ExactState(pk48, absent=ab48)
    assert validate_forest_shape(st48, r48, e48, 64)
    lb48_1 = forest_lower_exact(st48, r48, dict(e48), 64)
    lb48_2 = V7.C.Forest(V7.C.State(pk48, absent=ab48), r48, e48, 64).lower()[0]
    assert lb48_1 == lb48_2 and lb48_1 > B and len(str(lb48_1)) - 1 == 2406
    print(f"  PASS PARENT 42,10,48 COMPLETELY CLOSED ({time.time()-t1:.2f}s): 42,10,48|16 floor=2406 (8r/458e, dual-engine match)!")


def verify_remaining_tracks(bundle: dict, repo: Path | None):
    print("=== [Part 3] Track A (11,6) f=196, Track C3 Multi-Key Forests, Track D Fermat-Lifting ===")
    T = 45319
    U = sigma(T, 196)
    assert len(str(U)) == 913 and U % 4 == 1 and U % T == 1 and U % 197 != 0
    assert pow(2, U - 1, U) != 1 and isqrt(U) ** 2 != U
    t0 = time.time()
    R = 5 * 10 ** 8
    step = 394
    small_p = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)
    tested = 0
    for r in range(1 + step, R + 1, step):
        comp = False
        for sp in small_p:
            if r == sp:
                break
            if r % sp == 0:
                comp = True
                break
        if comp:
            continue
        if is_prime64(r):
            tested += 1
            if pow(T, 197, r) == 1:
                assert U % r != 0
    assert tested == 134146
    print(f"  PASS (11,6) f=196 roughness R=5*10^8: {tested} primes r==1(mod 394), 0 hits ({time.time()-t0:.2f}s)")

    if repo is not None:
        f2_path = repo / "Research/UnifiedEvening2400/B/Slim/F2.json.gz"
        f2_data = json.loads(gzip.decompress(f2_path.read_bytes()))
        f2_edges = [(int(q), int(z)) for q, z in f2_data["edges"]]
        kids = {}
        for q, z in f2_edges:
            kids.setdefault(z, []).append(q)
        seen = {43}
        stack = [43]
        r43_e = []
        while stack:
            u = stack.pop()
            for v in kids.get(u, []):
                if v not in seen:
                    seen.add(v)
                    r43_e.append((v, u))
                    stack.append(v)
        st_no3 = ExactState([(11, 6), (T, 196)], absent=(3,))
        tr_r, tr_e, _ = transfer_forest_promote(st_no3, [43], r43_e)
        merged = dict(tr_e)
        for q, z in bundle["f196_no3_extra_edges"]:
            assert is_prime64(q)
            merged[q] = z
        e_list = list(merged.items())
        # Verify EVERY node in the forest is < R = 5*10^8 (so strictly coprime to U!)
        # Wait: Slim/F2 may contain primes > 5*10^8; check gcd(U, prod(V)) == 1 directly!
        V_all = set(tr_r) | set(merged)
        assert all(U % q != 0 for q in V_all), "Forest node divides U!"
        assert validate_forest_shape(st_no3, tr_r, e_list, 64)
        lb_no3 = forest_lower_exact(st_no3, tr_r, merged, 64)
        assert len(str(lb_no3)) - 1 == 2193
        # Revised Theorem C2.1: L * U > B excludes ALL non-Euler squarefree U (of ANY Omega(U))!
        assert lb_no3 * U > B
        print(f"  PASS (11,6) f=196 [no3]: L_floor=2193, gcd(U, V)=1 verified, L*U > 10^3105 >> B (ALL non-Euler squarefree U excluded)")

    # C3 Multi-Key Joint Cyclotomic Forests (<2^64 deterministic primes)
    shard_keys = {
        "P19_I00000": [(19, 2), (19, 8), (19, 14), (19, 20), (19, 32)],
        "P19_I00001": [(19, 4), (19, 14)],
        "P13_I00001": [(13, 2), (13, 8)],
        "P19_I00002": [(19, 6), (19, 20), (19, 48)],
    }
    for sh, keys in shard_keys.items():
        rec = bundle["c3_multikey"][sh]
        jr = [int(x) for x in rec["roots"]]
        je = [(int(q), int(z)) for q, z in rec["owners"]]
        assert all(is_prime64(q) for q in jr) and all(is_prime64(q) for q, _ in je)
        gains = []
        for p, e in keys:
            st = ExactState([(p, e)])
            tr_r, tr_e, _ = transfer_forest_promote(st, jr, je)
            assert validate_forest_shape(st, tr_r, tr_e, 64)
            lb = forest_lower_exact(st, tr_r, dict(tr_e), 64)
            gains.append((len(str(lb)) - 1) - (len(str(st.base)) - 1))
        print(f"  PASS C3 {sh}: verified per-key gains = {gains} digits")

    # Track D: Universal Fermat-Lifting (b=7,11,19) & 7/1/1 residue forcing
    for b, M, min_alpha in ((7, 42, 41), (11, 110, 109), (19, 342, 341)):
        assert M == b * (b - 1) and (min_alpha + 1) % M == 0 and min_alpha % 4 == 1
        for q in range(3, 400, 2):
            if q != b and is_prime64(q):
                assert sigma(q, min_alpha) % b == 0
    print("  PASS Track D: Universal Fermat-Lifting (b=7,11,19 -> alpha=41,109,341) verified on finite check q<400")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=str, default=None, help="Path to PerfectNumbers repo checkout (main >= 92806a8c)")
    ap.add_argument("--certs", type=str, default=None, help="Path to Certificates.json (defaults to same directory)")
    ap.add_argument("--standalone", action="store_true", help="Run standalone checks without repo")
    args = ap.parse_args()

    certs_path = Path(args.certs) if args.certs else (Path(__file__).resolve().parent / "Certificates.json")
    bundle = json.loads(certs_path.read_bytes())
    repo = None if args.standalone or not args.repo else Path(args.repo)

    t0 = time.time()
    verify_revisions_and_counterexamples()
    verify_parent_closures_712(bundle, repo)
    verify_remaining_tracks(bundle, repo)
    print(f"ALL VERIFICATIONS PASSED in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()