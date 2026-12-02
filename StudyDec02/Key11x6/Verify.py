"""Unified pure-stdlib offline verifier for exact key (11, 6) -> singleton shard P11_I00002.

Run cold with assertions enabled and zero third-party packages:
    python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x6/Verify.py

What this verifier checks from first principles (exact integer & rational arithmetic only):
1. Key (11, 6) setup: sigma(11^6) = 43 * 45319, primality of (3, 5, 7, 11, 13, 19, 43, 45319),
   exact 98-element first-fiber domain for T = 45319 and strict power tail 514 via independent_dom.
2. Exact disjoint accounting of the 84 historical complete first fibers:
   21 frozen (FlashOvernight2400/Keys11/Residual.json)
   + 36 GeminiMorning (GeminiMorning2400/Key11x6/Certs/{Single,Split}Fibers11x6.json)
   + 6 Stage 1 (Research/Key11x6/CombinedReplay.json)
   + 16 Stage 2 (Research/Key11x6/Stage2/F{f}CompleteReplay.json)
   + 5 StudyDec02/F24 (StudyDec02/F24/Manifest.json)
   leaving exactly the 14 open first fibers {2, 4, 10, 12, 16, 60, 78, 96, 106, 130, 148, 166, 178, 196}.
3. Exact zero-deficit Hensel lift for T = 45319 (T - 1 = 2 * 3 * 7 * 13 * 83, 3^5099 > 10^2400)
   via Research/CrossKeys2400/EulerTail.py (ord_loss == 1 and eul_loss == 1 at weight w = 2).
4. Dual offline ECPP verification (both projective PrimeCheck.level and affine C.pc.level,
   terminating at deterministic PrimeCheck.prime64) for every > 2^64 prime in the bundle.
5. Complete node-by-node replay of every new first-fiber proof certificate:
   - conflict / ban5_conflict / ban5 / split35 (with exact rational certify_ban5 abundancy check)
   - split (reconstructing exact domain & tail via independent_dom and checking 100% AND coverage)
   - forest (dual independent exact recurrences: Compose.Forest AND Verify11x6.forest_lower_indep, > 10^2400)
   - rgp / rgp_cell / rgp_t5_cell (exact integer Rebated Supply-Aware GenericPrice + Theorem 4 cofactor-safe
     out_r + Theorem 5 excluded-exponent branch replay + cyclotomic exact-divisor coprimality, > 10^2400)
6. Frontier projection onto StudyDec02/Key11x16/OpenFrontier.json (closing singleton shard P11_I00002).
"""
import argparse, gzip, hashlib, json, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from math import gcd, prod
from pathlib import Path

if not __debug__:
    raise SystemExit("Verification requires assertions enabled; do not pass -O or -OO.")
sys.set_int_max_str_digits(0)

H = Path(__file__).resolve().parent
T = 45319
T_M1_FACTORS = {2: 1, 3: 1, 7: 1, 13: 1, 83: 1}
B = 10**2400
E_CAP = 5100  # 3^5099 > 10^2400

C = V = PrimeCheck = EulerTail = None


def bind_repo(repo: Path):
    global C, V, PrimeCheck, EulerTail
    R = repo.resolve() / "Research"
    for p in (R / "Nov25/Compose", R / "GeminiMorning2400/Key11x6", R / "NightSevenForest/Release"):
        assert p.is_dir(), f"Missing repo directory: {p}"
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import Compose as _C
    import Verify11x6 as _V
    C, V = _C, _V

    spec_pc = spec_from_file_location("FrozenProjectivePrimeCheck", R / "NightSevenForest/Release/PrimeCheck.py")
    PrimeCheck = module_from_spec(spec_pc)
    spec_pc.loader.exec_module(PrimeCheck)

    spec_et = spec_from_file_location("FrozenEulerTail", R / "CrossKeys2400/EulerTail.py")
    EulerTail = module_from_spec(spec_et)
    spec_et.loader.exec_module(EulerTail)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def floor10(n: int) -> int:
    return len(str(n)) - 1 if n > 0 else 0


def sig(q: int, k: int) -> int:
    return (q**(k + 1) - 1) // (q - 1)


def val_p(x: int, p: int) -> int:
    e = 0
    while x % p == 0:
        x //= p
        e += 1
    return e


def strip(x: int, q: int) -> int:
    while (d := gcd(x, q)) != 1:
        x //= d
    return x


def exact_state(rows, pr, ab):
    assert rows[0] == (11, 6) and len({q for q, _ in rows}) == len(rows)
    assert len(pr) == len(set(pr)) and len(ab) == len(set(ab))
    assert all(k >= 1 for _, k in rows)
    fixed = tuple(q for q, k in rows if k % 2)
    ps = prod(q for q, _ in rows)
    X = prod(q**k for q, k in rows)
    A = prod(s // (s & -s) for q, k in rows if (s := sig(q, k)))
    D = strip(A, ps)
    ban = (19, 7) + ab
    contradiction = (
        len(fixed) > 1
        or any(q % 4 != 1 or k % 4 != 1 for q, k in rows if k % 2)
        or gcd(A * ps * prod(pr, start=1), prod(ban, start=1)) != 1
        or any(A % (q**(k + 1)) == 0 for q, k in rows)
    )
    return X, A, D, bool(contradiction)


def certify_ban5(rows, pr, ab):
    assert 5 not in ab
    _, A, _, con = exact_state(rows, pr, ab)
    assert not con
    assert A % 43 == 0 or 43 in pr or any(q == 43 for q, _ in rows)
    assert A % 3 == 0 or 3 in pr or any(q == 3 for q, _ in rows)
    I = lambda p, e: Fraction(sig(p, e), p**e)
    assert I(3, 2) * I(5, 1) * I(13, 1) * I(11, 2) > 2
    assert sig(3, 2) == 13 and I(3, 4) * I(5, 1) * I(11, 2) * I(43, 2) > 2


def independent_dom(rows, r, pr, ab):
    X, _, D, con = exact_state(rows, pr, ab)
    assert not con and (r in pr or D % r == 0)
    v = val_p(D, r)
    coeff = X * D // (r**v)
    k = max(1, v)
    out = []
    while coeff * (r**k) <= B:
        xx, _, dd, conflict = exact_state(rows + [(r, k)], pr, ab)
        if not conflict and xx * dd <= B:
            out.append(k)
        k += 1
    assert coeff * (r**k) > B
    if v:
        assert V.child_domain(rows, r, absent=ab, present=pr) == (out, k)
    return out, k


def verify_hensel_zero_deficit(max_d: int):
    """Exact verification of EulerTail.calc(T=45319) -> ord_loss == 1 and eul_loss == 1 at weight w=2."""
    assert 3**5031 > B and 3**5030 <= B
    assert T > 5099 and PrimeCheck.prime64(T)
    assert prod(p**e for p, e in T_M1_FACTORS.items()) == T - 1
    assert all(PrimeCheck.prime64(p) for p in T_M1_FACTORS)
    # Check both ordinary and Euler zero-deficit lifts at max_d (sufficient for all d <= max_d)
    for euler in (False, True):
        loss, defs, _, _ = EulerTail.calc(T, T_M1_FACTORS, max_d, PrimeCheck.prime64, euler)
        assert loss == 1 and defs == {}, f"Unexpected Hensel deficit for euler={euler}: loss={loss}, defs={defs}"


@cache
def mult_order_mod_T(z: int) -> int:
    zm = z % T
    if zm == 0:
        return 0
    if zm == 1:
        return 1
    o = T - 1
    for p in T_M1_FACTORS:
        while o % p == 0 and pow(zm, o // p, T) == 1:
            o //= p
    return o


@cache
def rebate_info(z: int):
    """Exact LTE valuation parameters for z supplying T = 45319 (since T = 45319 > 5099 >= k+1)."""
    o = mult_order_mod_T(z)
    if o <= 1 or o > E_CAP:
        ord_o, b0 = 0, 0
    else:
        ord_o = o
        b0 = val_p(pow(z, o) - 1, T)
    if z % 4 == 1:
        if o == 0 or o > E_CAP or o % 2 != 0:
            eul_o, eul_b0 = 0, 0
        else:
            # Euler exponents satisfy k = 1 mod 4 -> k+1 = 2 mod 4 (even, not divisible by 4).
            if o % 4 == 0:
                eul_o, eul_b0 = 0, 0
            else:
                eul_o = o
                eul_b0 = val_p(pow(z, o) - 1, T)
    else:
        eul_o, eul_b0 = 0, 0
    return ord_o, b0, eul_o, eul_b0


def cyclotomic_coprime_exact(A_block: int, f: int, known_divs, m: int, check_prime_fn, max_k_cap: int = 200) -> bool:
    """Exact verification that no prime q_E = 1 mod 4(f+1), q_E = -1 mod m divides A_rem = A_block / known_divs."""
    rp = f + 1
    if not PrimeCheck.prime64(rp):
        return False
    A_rem = A_block
    sf = sig(T, f)
    for d0 in known_divs:
        assert check_prime_fn(d0) and sf % d0 == 0
        while A_rem % d0 == 0:
            A_rem //= d0
    if A_rem == 1:
        return True
    mod = 4 * rp * m
    assert gcd(m, 4 * rp) == 1
    inv_m = pow(m, -1, 4 * rp)
    t_crt = (2 * inv_m) % (4 * rp)
    r = (-1 + m * t_crt) % mod
    if r == 0:
        r = mod
    assert r % (4 * rp) == 1 and (r + 1) % m == 0
    if gcd(r, mod) != 1:
        return False
    comp = (A_rem * pow(r, -1, mod)) % mod
    if comp == 0:
        comp = mod
    if r * comp > A_rem:
        return True
    max_q = A_rem // comp
    if max_q < r:
        return True
    max_k = (max_q - r) // mod
    if max_k > max_k_cap:
        return False
    for k in range(max_k + 1):
        if A_rem % (r + k * mod) == 0:
            return False
    return True


def _verify_ecpp_chunk(args):
    repo_str, items = args
    bind_repo(Path(repo_str))
    verified = []
    for n, rows in items:
        assert n >= (1 << 64), f"Unnecessary ECPP entry below 2^64: {n}"
        p_proj = n
        p_aff = n
        for row in rows:
            assert row[0] == p_proj == p_aff
            p_proj = PrimeCheck.level(*row)
            p_aff = C.pc.level(*row)
            assert p_proj == p_aff
        assert PrimeCheck.prime64(p_proj)
        verified.append(n)
    return verified


_WORKER_VERIFIER = None


def _init_node_worker(repo_str, verified_ecpp_set):
    global _WORKER_VERIFIER
    bind_repo(Path(repo_str))
    _WORKER_VERIFIER = Key11x6Verifier({}, preverified_ecpp=verified_ecpp_set)


def _verify_subnode_worker(job):
    f, rows, pr, ab, node = job
    v = _WORKER_VERIFIER
    for k in v.stats:
        v.stats[k] = 0
    v.used_primes = set()
    min_fl = v.verify_node(rows, pr, ab, node)
    return f, min_fl, dict(v.stats), v.used_primes


class Key11x6Verifier:
    def __init__(self, ecpp_bundle: dict, check_unused_ecpp: bool = False, preverified_ecpp=None):
        self.prim = V.load_banks()
        self.ecpp_bundle = {int(q): rows for q, rows in ecpp_bundle.items()}
        self.preverified_ecpp = set(preverified_ecpp) if preverified_ecpp is not None else set()
        self.used_primes = set()
        self.stats = {
            "forest_leaves": 0,
            "rgp_leaves": 0,
            "splits": 0,
            "ban5": 0,
            "split35": 0,
            "conflicts": 0,
            "ecpp_verified": 0,
        }
        # Dual offline verification (projective PrimeCheck.level AND affine C.pc.level) for every bundled ECPP chain!
        for n, rows in self.ecpp_bundle.items():
            assert n >= (1 << 64), f"Unnecessary ECPP entry below 2^64: {n}"
            p_proj = n
            p_aff = n
            for row in rows:
                assert row[0] == p_proj == p_aff
                p_proj = PrimeCheck.level(*row)
                p_aff = C.pc.level(*row)
                assert p_proj == p_aff
            assert PrimeCheck.prime64(p_proj)
            self.preverified_ecpp.add(n)
            self.stats["ecpp_verified"] += 1
        self.check_unused_ecpp = check_unused_ecpp

    def check_prime(self, q: int) -> bool:
        q = int(q)
        if q not in self.used_primes:
            if q not in self.preverified_ecpp:
                assert self.prim.prime(q), f"Unproved prime: {q}"
            self.used_primes.add(q)
        return True

    def verify_forest(self, rows, pr, ab, cert):
        st = C.State(rows, present=pr, absent=ab)
        v = V.State(rows, present=pr, absent=ab)
        X, A, D, conflict = exact_state(rows, pr, ab)
        assert not conflict and not st.conflict and not v.conflict
        assert st.X == v.X == X and st.S == v.S == A and st.D == v.D == D
        rr = [int(x) for x in cert["roots"]]
        edges = [(int(u), int(w)) for u, w in cert["owners"]]
        hd = int(cert["head"])
        for q, _ in rows:
            self.check_prime(q)
        for q in pr + ab:
            self.check_prime(q)
        C.validate_forest(st, rr, edges, hd, self.check_prime)
        assert V.validate_shape(v, rr, edges, hd)
        ff = C.Forest(st, rr, edges, hd)
        val1 = ff.lower()[0]
        val2 = V.forest_lower_indep(v, rr, dict(edges), hd)
        assert val1 == val2 and val1 > B, f"Forest bound failed: {floor10(val1)} vs {floor10(val2)}"
        self.stats["forest_leaves"] += 1
        return floor10(val1)

    def verify_rgp(self, rows, pr, ab, cert):
        """Exact pure-integer verification of Rebated Supply-Aware GP + Theorem 4 + Theorem 5 + cyclotomic coprimality."""
        assert rows[0] == (11, 6) and rows[1][0] == T
        f = rows[1][1]
        for q, _ in rows:
            self.check_prime(q)
        for q in pr + ab:
            self.check_prime(q)

        X, A, D, conflict = exact_state(rows, pr, ab)
        st = C.State(rows, present=pr, absent=ab)
        assert not conflict and not st.conflict and st.X == X and st.D == D

        h_eul = any(a % 2 == 1 for _, a in rows)
        ban_set = {2, 7, 11, 19, T} | set(st.bad)
        ban_prod = prod(ban_set - {2, T}, start=1)
        t_sup = sum(val_p(sig(q, a), T) for q, a in rows if q != T)
        assert t_sup <= f
        d = f - t_sup

        Qprod = prod(q for q, _ in rows)
        blocks = []
        A_block = None
        for q, a in rows:
            s = sig(q, a)
            s //= (s & -s)
            b = strip(s, Qprod)
            if b > 1:
                blocks.append(b)
                if q == T:
                    A_block = b
        if prod(blocks, start=1) != D:
            blocks = [D]
            A_block = None

        known_A_divs = tuple(int(x) for x in cert.get("known_A_divs", ()))
        for kd in known_A_divs:
            self.check_prime(kd)

        # Verify roots and acyclic rooted forest
        row_primes = {q for q, _ in rows}
        raw_roots = [int(x) for x in cert["roots"]]
        assert len(raw_roots) == len(set(raw_roots))
        for r in raw_roots:
            self.check_prime(r)
            assert r not in row_primes and r not in ban_set and (D % r == 0 or r in pr)
        roots = raw_roots

        raw_owner = cert.get("owner", cert.get("owners", []))
        if isinstance(raw_owner, dict):
            owner_items = [(int(u), int(w)) for u, w in raw_owner.items()]
        else:
            owner_items = [(int(u), int(w)) for u, w in raw_owner]

        # Build clean reachable rooted forest from roots and verify EVERY reachable node is prime
        kids_raw = {}
        for u, w in owner_items:
            if u not in row_primes and w not in row_primes and u not in ban_set and w not in ban_set:
                kids_raw.setdefault(w, []).append(u)
        labels = set()
        owner = {}
        queue = list(roots)
        while queue:
            z = queue.pop()
            if z in labels:
                continue
            self.check_prime(z)
            labels.add(z)
            for ch in kids_raw.get(z, ()):
                if ch not in labels and ch not in roots:
                    self.check_prime(ch)
                    owner[ch] = z
                    queue.append(ch)
        kids = {}
        for z, q in owner.items():
            kids.setdefault(q, []).append(z)
        # Verify acyclicity (every node reaches a root)
        for z in labels:
            cur = z
            seen = set()
            while cur in owner:
                assert cur not in seen, f"Cycle detected at {cur}"
                seen.add(cur)
                cur = owner[cur]
            assert cur in roots

        # Verify Theorem 5 skip pairs (Branch B sub-certificates)
        skips = [(int(z), int(e)) for z, e in cert.get("skips", ())]
        skip_certs = cert.get("skip_certs", {})
        skip_set = set()
        for z, e in skips:
            self.check_prime(z)
            assert z in labels and e >= 2 and e % 2 == 0
            skey = f"{z}:{e}"
            assert skey in skip_certs, f"Missing skip certificate for {skey}"
            sc = skip_certs[skey]
            rowsB = rows + [(z, e)]
            mode = sc.get("mode")
            if mode == "rgp":
                # Note: Branch B can only use skips already proven BEFORE this skip (ordered induction!)
                sub_cert = dict(sc, skips=list(skip_set), skip_certs={f"{a}:{b}": skip_certs[f"{a}:{b}"] for a, b in skip_set}, known_A_divs=known_A_divs)
                # Ensure no infinite recursion by checking mode="rgp" with already-proven skip_set!
                self._verify_rgp_core(rowsB, pr, ab, sub_cert, preverified_skips=skip_set)
            elif mode == "compose_forest":
                self.verify_node(rowsB, pr, ab, sc["cert"])
            else:
                raise AssertionError(f"Unknown skip cert mode: {mode}")
            skip_set.add((z, e))

        res = self._verify_rgp_core(rows, pr, ab, dict(cert, roots=roots, owner=list(owner.items()), known_A_divs=known_A_divs), preverified_skips=skip_set)
        self.stats["rgp_leaves"] += 1
        return res

    def _verify_rgp_core(self, rows, pr, ab, cert, preverified_skips):
        f = rows[1][1]
        X, A, D, conflict = exact_state(rows, pr, ab)
        st = C.State(rows, present=pr, absent=ab)
        if conflict or st.conflict:
            return 9999
        h_eul = any(a % 2 == 1 for _, a in rows)
        ban_set = {2, 7, 11, 19, T} | set(st.bad)
        ban_prod = prod(ban_set - {2, T}, start=1)
        t_sup = sum(val_p(sig(q, a), T) for q, a in rows if q != T)
        if t_sup > f:
            return 9999
        d = f - t_sup

        Qprod = prod(q for q, _ in rows)
        blocks = []
        A_block = None
        for q, a in rows:
            s = sig(q, a)
            s //= (s & -s)
            b = strip(s, Qprod)
            if b > 1:
                blocks.append(b)
                if q == T:
                    A_block = b
        if prod(blocks, start=1) != D:
            blocks = [D]
            A_block = None

        known_A_divs = tuple(int(x) for x in cert.get("known_A_divs", ()))
        row_primes = {q for q, _ in rows}
        roots = [int(r) for r in cert["roots"] if int(r) not in row_primes and int(r) not in ban_set and (D % int(r) == 0 or int(r) in pr)]
        for r in roots:
            self.check_prime(r)
        raw_owner = cert.get("owner", cert.get("owners", []))
        owner_items = list(raw_owner.items()) if isinstance(raw_owner, dict) else list(raw_owner)
        kids_raw = {}
        for u, w in owner_items:
            u, w = int(u), int(w)
            if u not in row_primes and w not in row_primes and u not in ban_set and w not in ban_set:
                kids_raw.setdefault(w, []).append(u)
        labels = set()
        owner = {}
        queue = list(roots)
        while queue:
            z = queue.pop()
            if z in labels:
                continue
            self.check_prime(z)
            labels.add(z)
            for ch in kids_raw.get(z, ()):
                if ch not in labels and ch not in roots:
                    self.check_prime(ch)
                    owner[ch] = z
                    queue.append(ch)
        kids = {}
        for z, q in owner.items():
            kids.setdefault(q, []).append(z)
        U = X * D * prod(labels, start=1)
        head_cof = int(cert.get("head_cof", 48))
        skip_set = set(preverified_skips)

        @cache
        def ak(q, k):
            ks = kids.get(q)
            if not ks:
                return ()
            return tuple(z for z in ks if ((k + 1) % z == 0 if q % z == 1 else pow(q, k + 1, z) == 1))

        @cache
        def cof(z, k):
            return strip(sig(z, k), U)

        @cache
        def local_reb(z):
            ord_o, b0, _, _ = rebate_info(z)
            max_reb = T**(2 * b0) if b0 else 1
            best = B + 1
            for k in range(2, E_CAP, 2):
                if (z, k) in skip_set:
                    continue
                zk = z**k
                if zk // max_reb >= best:
                    return best
                if gcd(sig(z, k), ban_prod) == 1:
                    if ord_o and (k + 1) % ord_o == 0:
                        w = zk // max_reb
                        assert w >= 1, f"Rebate underflow for ({z}, {k})"
                    else:
                        w = zk
                    val = w
                    for q in ak(z, k):
                        val *= local_reb(q)
                        if val >= best:
                            break
                    if val < best:
                        best = val
            raise AssertionError(f"Rebated tail exceeded E_CAP for z={z}")

        def make_local_net(q_cap):
            @cache
            def loc(z):
                c = val_p(D, z)
                best = B + 1
                cnt = 0
                for k in range(2, E_CAP, 2):
                    if k < c or (z, k) in skip_set:
                        continue
                    w = z**(k - c)
                    if w >= best:
                        return best
                    if gcd(sig(z, k), ban_prod) == 1:
                        cnt += 1
                        if cnt <= head_cof and q_cap != -1:
                            cf = cof(z, k)
                            c_fac = cf if (q_cap == 0 or cf < q_cap) else 1
                        else:
                            c_fac = 1
                        val = w * c_fac
                        for q in ak(z, k):
                            val *= loc(q)
                            if val >= best:
                                break
                        if val < best:
                            best = val
                raise AssertionError(f"Net tail exceeded E_CAP for z={z}")
            return loc

        def price_except_reb(z_cut):
            path = {z_cut}
            q = z_cut
            while q in owner:
                q = owner[q]
                path.add(q)

            @cache
            def comp(q):
                if q not in path:
                    return local_reb(q)
                if q == z_cut:
                    return 1
                ord_o, b0, _, _ = rebate_info(q)
                max_reb = T**(2 * b0) if b0 else 1
                best = B + 1
                for k in range(2, E_CAP, 2):
                    if (q, k) in skip_set:
                        continue
                    qk = q**k
                    if qk // max_reb >= best:
                        return best
                    if gcd(sig(q, k), ban_prod) == 1:
                        if ord_o and (k + 1) % ord_o == 0:
                            w = qk // max_reb
                            assert w >= 1
                        else:
                            w = qk
                        val = w
                        for r in ak(q, k):
                            val *= comp(r)
                            if val >= best:
                                break
                        if val < best:
                            best = val
                raise AssertionError(f"Reb exc tail exceeded for {q}")
            return prod(comp(r) for r in roots)

        loc_net_full = make_local_net(0)

        def price_except_net_full(z_cut):
            path = {z_cut}
            q = z_cut
            while q in owner:
                q = owner[q]
                path.add(q)

            @cache
            def comp(q):
                if q not in path:
                    return loc_net_full(q)
                if q == z_cut:
                    return 1
                c = val_p(D, q)
                best = B + 1
                cnt = 0
                for k in range(2, E_CAP, 2):
                    if k < c or (q, k) in skip_set:
                        continue
                    w = q**(k - c)
                    if w >= best:
                        return best
                    if gcd(sig(q, k), ban_prod) == 1:
                        cnt += 1
                        c_fac = cof(q, k) if cnt <= head_cof else 1
                        val = w * c_fac
                        for r in ak(q, k):
                            val *= comp(r)
                            if val >= best:
                                break
                        if val < best:
                            best = val
                raise AssertionError(f"Net exc tail exceeded for {q}")
            return prod(comp(r) for r in roots)

        M = prod(local_reb(r) for r in roots)
        if h_eul:
            val1 = X * (T**(2 * d)) * M
            val2 = X * D * prod(loc_net_full(r) for r in roots)
            best_v = max(val1, val2)
            assert best_v > B, f"Fixed-Euler RGP bound failed: {floor10(best_v)}"
            return floor10(best_v)

        euler_nodes = sorted(z for z in labels if z % 4 == 1 and gcd(z + 1, ban_prod) == 1)
        legal_e1 = set()
        for z in euler_nodes:
            if D % z == 0:
                xx, _, dd, con1 = exact_state(rows + [(z, 1)], pr, ab)
                if con1 or xx * dd > B:
                    continue
            legal_e1.add(z)

        # Case alpha >= 5 (Euler exponent >= 5)
        worst_M = M
        for z in euler_nodes:
            _, _, eul_o, eul_b0 = rebate_info(z)
            reb_e = T**(2 * eul_b0) if eul_b0 else 1
            cand = price_except_reb(z) * max(1, (z**5) // reb_e)
            if cand < worst_M:
                worst_M = cand
        qbig = X * (T**(2 * d)) * worst_M
        assert qbig > B, f"RGP alpha>=5 bound failed: {floor10(qbig)}"

        # Case alpha == 1 across all i = 0..d
        eul_by_i = {}
        for z in euler_nodes:
            if z not in legal_e1:
                continue
            vz = val_p(z + 1, T)
            if vz <= d:
                eul_by_i.setdefault(vz, []).append(z)

        worst_a1 = None
        P_cached = None
        for i in range(d + 1):
            m = T**i
            Q = max(5, 2 * m - 1)
            out_l = X * Q * (T**(2 * (d - i))) * M
            if out_l > B:
                cb = out_l
            else:
                cop = True
                for bj in blocks:
                    if bj == 43 or Q > bj or Q * ((-bj) % m) > bj:
                        continue
                    if bj == A_block and PrimeCheck.prime64(f + 1):
                        if cyclotomic_coprime_exact(bj, f, known_A_divs, m, self.check_prime, max_k_cap=200):
                            continue
                    cop = False
                    break
                if cop:
                    if P_cached is None or X * D * Q * P_cached <= B:
                        loc_q = make_local_net(Q)
                        P_cached = prod(loc_q(r) for r in roots)
                    out_r = X * D * Q * P_cached
                else:
                    out_r = 0
                cb = max(out_l, out_r)
            for z in eul_by_i.get(i, ()):
                el = X * z * (T**(2 * (d - i))) * price_except_reb(z)
                if el > B:
                    ez = el
                else:
                    ez = max(el, X * D * (1 if D % z == 0 else z) * price_except_net_full(z))
                if ez < cb:
                    cb = ez
            assert cb > B, f"RGP alpha==1 failed at i={i}: {floor10(cb)}"
            if worst_a1 is None or cb < worst_a1:
                worst_a1 = cb
        return min(floor10(qbig), floor10(worst_a1))

    def verify_node(self, rows, pr, ab, cert):
        m = cert["method"]
        if m == "conflict":
            assert exact_state(rows, pr, ab)[3]
            self.stats["conflicts"] += 1
            return 9999
        if m == "ban5_conflict":
            certify_ban5(rows, pr, ab)
            assert exact_state(rows, pr, (*ab, 5))[3]
            self.stats["conflicts"] += 1
            self.stats["ban5"] += 1
            return 9999
        if m == "ban5":
            certify_ban5(rows, pr, ab)
            self.stats["ban5"] += 1
            return self.verify_node(rows, pr, (*ab, 5), cert["child"])
        if m == "split35":
            assert 3 not in pr + ab and 5 not in ab
            self.stats["split35"] += 1
            f1 = self.verify_node(rows, pr, (*ab, 3), cert["no3"])
            certify_ban5(rows, (*pr, 3), ab)
            f2 = self.verify_node(rows, (*pr, 3), (*ab, 5), cert["has3"])
            return min(f1, f2)
        if m == "forest":
            return self.verify_forest(rows, pr, ab, cert)
        if m in ("rgp", "rgp_cell", "rgp_t5_cell"):
            return self.verify_rgp(rows, pr, ab, cert)
        if m == "split":
            r = int(cert["pivot"])
            self.check_prime(r)
            dom, tail = independent_dom(rows, r, pr, ab)
            assert cert["domain"] == dom and cert["tail"] == tail, f"Domain mismatch for pivot {r}"
            cases = cert["cases"]
            assert set(cases.keys()) == {str(k) for k in dom}, f"Incomplete split coverage for pivot {r}"
            self.stats["splits"] += 1
            min_fl = 9999
            for k in dom:
                fl = self.verify_node(rows + [(r, k)], pr, ab, cases[str(k)])
                if fl < min_fl:
                    min_fl = fl
            return min_fl
        raise AssertionError(f"Unknown certificate method: {m}")


def verify_historical_84(repo: Path):
    """Reconstruct exact 98-element domain of (11,6) and verify exact disjoint union of the 84 historical fibers."""
    assert sig(11, 6) == 43 * T
    assert all(PrimeCheck.prime64(q) for q in (3, 5, 7, 11, 13, 19, 43, T))
    dom98, tail514 = independent_dom([(11, 6)], T, (), ())
    assert len(dom98) == 98 and tail514 == 514

    R = repo.resolve()
    # 1. 21 frozen accepted
    f0 = json.loads((R / "Research/FlashOvernight2400/Keys11/Residual.json").read_bytes())["keys"]["11:6"]
    s_frozen = set(f0["accepted"])
    assert len(s_frozen) == 21 and sorted(f0["accepted"] + f0["residual"]) == dom98

    # 2. 36 GeminiMorning
    cdir = R / "Research/GeminiMorning2400/Key11x6/Certs"
    s_gemini = {int(f) for fn in ("SingleFibers11x6.json", "SplitFibers11x6.json") for f in json.loads((cdir / fn).read_bytes())}
    assert len(s_gemini) == 36 and not (s_frozen & s_gemini)

    # 3. 6 Stage 1 (Research/Key11x6/CombinedReplay.json)
    s_stage1 = set(json.loads((R / "Research/Key11x6/CombinedReplay.json").read_bytes())["new_complete_fibers"])
    assert len(s_stage1) == 6 and not ((s_frozen | s_gemini) & s_stage1)

    # 4. 16 Stage 2 (Research/Key11x6/Stage2/F{f}CompleteReplay.json)
    stage2_expected = [28, 30, 36, 40, 42, 46, 52, 58, 70, 82, 102, 112, 136, 150, 156, 162]
    s_stage2 = set()
    for f in stage2_expected:
        rp = R / f"Research/Key11x6/Stage2/F{f}CompleteReplay.json"
        doc = json.loads(rp.read_bytes())
        assert f in doc.get("new_complete_fibers", []) or doc.get("f") == f
        s_stage2.add(f)
    assert len(s_stage2) == 16 and not ((s_frozen | s_gemini | s_stage1) & s_stage2)

    # 5. 5 StudyDec02/F24 (StudyDec02/F24/Manifest.json)
    m24 = json.loads((R / "StudyDec02/F24/Manifest.json").read_bytes())
    s_f24 = set(m24["complete_firsts"])
    assert len(s_f24) == 5 and not ((s_frozen | s_gemini | s_stage1 | s_stage2) & s_f24)

    hist = s_frozen | s_gemini | s_stage1 | s_stage2 | s_f24
    assert len(hist) == 84
    rem14 = sorted(set(dom98) - hist)
    assert rem14 == [2, 4, 10, 12, 16, 60, 78, 96, 106, 130, 148, 166, 178, 196]
    assert m24["remaining_firsts"] == rem14
    return dom98, tail514, hist, rem14


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=H.parents[1])
    ap.add_argument("--bundle", type=Path, default=H / "Certificates.json.gz")
    ap.add_argument("--fibers", nargs="*", type=int, help="Optional subset of fibers to replay")
    ap.add_argument("--workers", type=int, default=1, help="Pure-stdlib ProcessPoolExecutor workers (default 1)")
    ap.add_argument("--strict-unused-ecpp", action="store_true")
    args = ap.parse_args()

    t0 = time.monotonic()
    bind_repo(args.repo)
    dom98, tail514, hist84, rem14 = verify_historical_84(args.repo)
    print(f"[1/5] Historical 84/98 baseline verified (tail={tail514}, remaining14={rem14})", flush=True)

    bundle_path = args.bundle
    raw = bundle_path.read_bytes()
    b_sha = hashlib.sha256(raw).hexdigest()
    doc = json.loads(gzip.decompress(raw) if bundle_path.suffix == ".gz" else raw)
    assert tuple(doc["key"]) == (11, 6) and doc["T"] == T

    verify_hensel_zero_deficit(max(rem14))
    print(f"[2/5] Exact zero-deficit Hensel lift verified for T={T} up to d={max(rem14)} (ord_loss=1, eul_loss=1)", flush=True)

    ecpp_items = [(int(q), rows) for q, rows in doc.get("ecpp", {}).items()]
    t_ecpp = time.monotonic()
    if args.workers > 1 and len(ecpp_items) > 0:
        chunk_sz = max(1, (len(ecpp_items) + args.workers * 4 - 1) // (args.workers * 4))
        chunks = [(str(args.repo), ecpp_items[i:i + chunk_sz]) for i in range(0, len(ecpp_items), chunk_sz)]
        verified_ecpp = set()
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for res_chunk in ex.map(_verify_ecpp_chunk, chunks):
                verified_ecpp.update(res_chunk)
        assert len(verified_ecpp) == len(ecpp_items)
    else:
        verified_ecpp = set(_verify_ecpp_chunk((str(args.repo), ecpp_items)))
    print(f"[3/5] Dual offline ECPP verified (projective + affine): {len(verified_ecpp)} chains ({round(time.monotonic()-t_ecpp, 2)}s)", flush=True)

    target_fs = sorted(int(k) for k in doc["fibers"])
    if args.fibers:
        target_fs = [f for f in args.fibers if str(f) in doc["fibers"]]

    verified_new = []
    per_fiber = {}
    agg_stats = {
        "forest_leaves": 0, "rgp_leaves": 0, "splits": 0,
        "ban5": 0, "split35": 0, "conflicts": 0, "ecpp_verified": len(verified_ecpp),
    }
    all_used_primes = set()

    if args.workers > 1:
        main_v = Key11x6Verifier({}, preverified_ecpp=verified_ecpp)
        jobs = []
        pending = {}
        fiber_min = {}
        fiber_meth = {}
        t_fibers = time.monotonic()

        def enqueue_sharded(f, rows, pr, ab, node, depth):
            m = node["method"]
            if m == "split" and depth < 2:
                r = int(node["pivot"])
                main_v.check_prime(r)
                dom, tail = independent_dom(rows, r, pr, ab)
                assert node["domain"] == dom and node["tail"] == tail, f"Domain mismatch for pivot {r}"
                cases = node["cases"]
                assert set(cases.keys()) == {str(k) for k in dom}, f"Incomplete split coverage for pivot {r}"
                agg_stats["splits"] += 1
                for k in dom:
                    enqueue_sharded(f, rows + [(r, k)], pr, ab, cases[str(k)], depth + 1)
                return
            jobs.append((f, rows, pr, ab, node))
            pending[f] = pending.get(f, 0) + 1

        for f in target_fs:
            assert f in rem14, f"Fiber {f} is not in expected remaining 14!"
            fcert = doc["fibers"][str(f)]
            rows0 = [(11, 6), (T, f)]
            ab0 = tuple(int(x) for x in fcert.get("absent", ()))
            pr0 = tuple(int(x) for x in fcert.get("present", ()))
            if ab0 == (5,):
                certify_ban5(rows0, pr0, ())
            else:
                assert ab0 == () and pr0 == ()
            fiber_min[f] = 9999
            fiber_meth[f] = fcert["proof"]["method"]
            enqueue_sharded(f, rows0, pr0, ab0, fcert["proof"], 0)
        all_used_primes.update(main_v.used_primes)

        with ProcessPoolExecutor(
            max_workers=min(args.workers, len(jobs)),
            initializer=_init_node_worker,
            initargs=(str(args.repo), verified_ecpp),
        ) as ex:
            futs = [ex.submit(_verify_subnode_worker, j) for j in jobs]
            for fut in as_completed(futs):
                f, min_fl, st_f, up_f = fut.result()
                if min_fl < fiber_min[f]:
                    fiber_min[f] = min_fl
                for k_s in ("forest_leaves", "rgp_leaves", "splits", "ban5", "split35", "conflicts"):
                    agg_stats[k_s] += st_f[k_s]
                all_used_primes.update(up_f)
                pending[f] -= 1
                if pending[f] == 0:
                    sec = round(time.monotonic() - t_fibers, 2)
                    verified_new.append(f)
                    per_fiber[f] = dict(min_floor=fiber_min[f], wall_seconds_from_phase4=sec, top_method=fiber_meth[f])
                    print(f"  [VERIFIED] f={f:3d}: min_floor={fiber_min[f]:4d} (>2400) method={fiber_meth[f]:12s} (t+{sec}s)", flush=True)
        verified_new.sort()
    else:
        verifier = Key11x6Verifier({}, preverified_ecpp=verified_ecpp)
        for f in target_fs:
            tf = time.monotonic()
            assert f in rem14, f"Fiber {f} is not in expected remaining 14!"
            fcert = doc["fibers"][str(f)]
            rows0 = [(11, 6), (T, f)]
            ab0 = tuple(int(x) for x in fcert.get("absent", ()))
            pr0 = tuple(int(x) for x in fcert.get("present", ()))
            if ab0 == (5,):
                certify_ban5(rows0, pr0, ())
            else:
                assert ab0 == () and pr0 == ()
            min_fl = verifier.verify_node(rows0, pr0, ab0, fcert["proof"])
            sec = round(time.monotonic() - tf, 2)
            verified_new.append(f)
            per_fiber[f] = dict(min_floor=min_fl, seconds=sec, top_method=fcert["proof"]["method"])
            print(f"  [VERIFIED] f={f:3d}: min_floor={min_fl:4d} (>2400) method={fcert['proof']['method']:12s} ({sec}s)", flush=True)
        for k_s in ("forest_leaves", "rgp_leaves", "splits", "ban5", "split35", "conflicts"):
            agg_stats[k_s] = verifier.stats[k_s]
        all_used_primes = verifier.used_primes

    if args.strict_unused_ecpp and not args.fibers:
        unused = verified_ecpp - all_used_primes
        assert not unused, f"Found {len(unused)} unused ECPP entries!"

    whole_closed = (sorted(verified_new) == rem14)
    print(f"[4/5] Replayed {len(verified_new)}/{len(rem14)} new fibers; stats={agg_stats}", flush=True)

    frontier = json.loads((args.repo / "StudyDec02/Key11x16/OpenFrontier.json").read_bytes())
    assert frontier["KeyToShards"]["11,6"] == ["P11_I00002"]
    assert frontier["closed"] == 3039 and frontier["open"] == 33 and frontier["distinctKeys"] == 40
    if whole_closed:
        assert hist84 | set(verified_new) == set(dom98) and not (hist84 & set(verified_new))
        print(f"[5/5] WHOLE KEY (11,6) CLOSED 98/98 -> SHARD P11_I00002 CLOSED! Frontier: 3040/3072 closed, 32 open, 39 distinct keys.", flush=True)
    else:
        still = sorted(set(rem14) - set(verified_new))
        print(f"[5/5] Partial replay: {84 + len(verified_new)}/98 closed; remaining={still}", flush=True)

    summary = dict(
        key=[11, 6],
        T=T,
        tail=tail514,
        bundle=bundle_path.name,
        bundle_sha256=b_sha,
        historical_closed=84,
        new_closed=verified_new,
        total_closed=84 + len(verified_new),
        whole_key_closed=whole_closed,
        shard_closed="P11_I00002" if whole_closed else None,
        frontier_closed=3040 if whole_closed else 3039,
        frontier_open=32 if whole_closed else 33,
        frontier_distinct_keys=39 if whole_closed else 40,
        stats=agg_stats,
        per_fiber=per_fiber,
        elapsed_seconds=round(time.monotonic() - t0, 2),
    )
    print("SUMMARY_JSON:", json.dumps(summary))


if __name__ == "__main__":
    main()
