"""Replay the repaired Gemini (11,6) candidate and report any open leaves.

    python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x6/Verify.py --workers 16

This entry point rebuilds the first-fiber domain, checks the historical roster,
and runs exact proofs for the 14 candidate fibers. The historical arithmetic
has separate replay entry points. An open leaf makes this process exit 1.
"""
import argparse, gzip, hashlib, json, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from functools import cache, lru_cache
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
EULER_3500201_EDGES = (
    (1231, 583367), (4591, 583367), (60217, 583367),
    (10528717963958615161331, 583367),
    (37, 1231), (1051, 1231), (379, 1231), (2297, 1231),
    (2689, 1231), (1487682491, 1231),
    (127, 4591), (55333, 4591), (254322041, 4591), (36825984292217, 4591),
    (9517447, 60217), (181, 60217), (1072901, 60217), (6155350151, 60217),
)

C = V = PrimeCheck = EulerTail = AffineDivisor = None
RepairRoots = {}


def bind_repo(repo: Path):
    global C, V, PrimeCheck, EulerTail, AffineDivisor, RepairRoots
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

    spec_affine = spec_from_file_location("FrozenAffineDivisor", R / "ProofTreeV22/AffineDivisor.py")
    AffineDivisor = module_from_spec(spec_affine)
    spec_affine.loader.exec_module(AffineDivisor)

    hints = json.loads((repo.resolve() / "StudyDec02/Key11x6/RepairRoots.json").read_bytes())
    RepairRoots = {
        (tuple(map(tuple, item["rows"])), tuple(item["present"]), tuple(item["absent"])): item["roots"]
        for item in hints
    }
    assert len(RepairRoots) == len(hints)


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
        b0, mod = 1, T * T
        while pow(z, o, mod) == 1:
            b0 += 1
            mod *= T
    if z % 4 == 1:
        # Euler exponents have k+1 = 2 mod 4. Odd orders can divide k+1.
        eul_o, eul_b0 = (ord_o, b0) if o % 4 else (0, 0)
    else:
        eul_o, eul_b0 = 0, 0
    return ord_o, b0, eul_o, eul_b0


def no_linear_euler_divisor(block, m, lo, hi, order=1):
    """Exclude v_q(block)=1 by exact CRT and bounded divisor or cofactor enumeration."""
    if block < lo or lo > hi:
        return True
    # For a divisor of Phi_order(T), the exceptional divisor order itself
    # must be handled before imposing q = 1 mod (4*order).
    if order > 1 and block % order == 0:
        if lo <= order <= hi and order % 4 == 1 and (order + 1) % m == 0:
            return False
        block = strip(block, order)
    mod = 4 * order * m
    residue = (-1 + m * ((2 * pow(m, -1, 4 * order)) % (4 * order))) % mod
    assert residue % (4 * order) == 1 and (residue + 1) % m == 0
    inverse = pow(residue, -1, mod)
    q0 = lo + (residue - lo) % mod
    clo = (block + hi - 1) // hi
    c0 = clo + (block * inverse - clo) % mod
    cmax = block // lo
    qmax = min(hi, block // c0)
    nq = (qmax - q0) // mod + 1
    nc = (cmax - c0) // mod + 1
    if min(nq, nc) <= 0:
        return True
    if min(nq, nc) > 200:
        if nq * nc > mod:
            return False
        # The next modulus gives a linear congruence in the quotient
        # coordinates of q and block/q. Try the containing rectangle first.
        s = block * inverse % mod
        if not AffineDivisor.count(
            (q0 - residue) // mod, (qmax - residue) // mod,
            (c0 - s) // mod, (cmax - s) // mod,
            -s * inverse, (block - residue * s) // mod * inverse, mod,
        ):
            return True
        deep_m = m * T
        deeper = (-1 + deep_m * ((2 * pow(deep_m, -1, 4 * order)) % (4 * order))) % (mod * T)
        try:
            return all(block % q**2 == 0 for q in AffineDivisor.divisors(
                block, mod, residue, q0, qmax, T, deeper, [0, 0, 0, 0]
            ))
        except AffineDivisor.Limit:
            return False
    for divisor in range(q0, qmax + 1, mod) if nq <= nc else range(c0, cmax + 1, mod):
        other, remainder = divmod(block, divisor)
        q = divisor if nq <= nc else other
        if not remainder and other > 0 and (q + 1) % (m * T) and block % q**2:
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
    v.open_rgp = []
    min_fl = v.verify_node(rows, pr, ab, node)
    return f, min_fl, dict(v.stats), v.used_primes, v.open_rgp


class OpenRGP(Exception):
    pass


class Key11x6Verifier:
    def __init__(self, ecpp_bundle: dict, check_unused_ecpp: bool = False, preverified_ecpp=None):
        self.prim = V.load_banks()
        self.ecpp_bundle = {int(q): rows for q, rows in ecpp_bundle.items()}
        self.preverified_ecpp = set(preverified_ecpp) if preverified_ecpp is not None else set()
        self.used_primes = set()
        self.open_rgp = []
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
        assert not conflict and not st.conflict and (st.X, st.S, st.D) == (X, A, D)

        known_A_divs = tuple(int(x) for x in cert.get("known_A_divs", ()))
        for kd in known_A_divs:
            assert self.check_prime(kd) and sig(T, f) % kd == 0

        # Verify Theorem 5 skip pairs (Branch B sub-certificates)
        skips = [(int(z), int(e)) for z, e in cert.get("skips", ())]
        skip_certs = cert.get("skip_certs", {})
        skip_set = set()
        for z, e in skips:
            self.check_prime(z)
            assert z not in dict(rows) and e >= 2 and e % 2 == 0 and (z, e) not in skip_set
            skey = f"{z}:{e}"
            assert skey in skip_certs, f"Missing skip certificate for {skey}"
            sc = skip_certs[skey]
            rowsB = rows + [(z, e)]
            mode = sc.get("mode")
            if mode == "rgp":
                # Note: Branch B can only use skips already proven BEFORE this skip (ordered induction!)
                sub_cert = dict(sc, known_A_divs=known_A_divs)
                try:
                    self._verify_rgp_bound(rowsB, pr, ab, sub_cert, skip_set)
                except OpenRGP:
                    continue
            elif mode == "compose_forest":
                before = len(self.open_rgp)
                if not self.verify_node(rowsB, pr, ab, sc["cert"]):
                    del self.open_rgp[before:]
                    continue
            else:
                raise AssertionError(f"Unknown skip cert mode: {mode}")
            skip_set.add((z, e))

        res = self._verify_rgp_bound(rows, pr, ab, cert, skip_set)
        self.stats["rgp_leaves"] += 1
        return res

    def _verify_rgp_bound(self, rows, pr, ab, cert, skips):
        try:
            return self._verify_rgp_core(rows, pr, ab, cert, skips)
        except OpenRGP:
            enlarged = dict(cert, head_cof=max(192, int(cert.get("head_cof", 48))))
            try:
                return self._verify_rgp_core(rows, pr, ab, enlarged, skips, split_depth=2)
            except OpenRGP:
                added = RepairRoots.get((tuple(rows), pr, ab), ())
                if not added:
                    raise
                enlarged["roots"] = sorted({*map(int, cert["roots"]), *added})
                return self._verify_rgp_core(rows, pr, ab, enlarged, skips, split_depth=3)

    def _verify_rgp_core(self, rows, pr, ab, cert, preverified_skips, split_depth=0):
        f = rows[1][1]
        X, A, D, conflict = exact_state(rows, pr, ab)
        st = C.State(rows, present=pr, absent=ab)
        if conflict or st.conflict:
            return 9999
        h_eul = any(a % 2 == 1 for _, a in rows)
        ban_set = {2, *st.bad}
        ban_prod = prod(st.bad)
        t_sup = sum(val_p(sig(q, a), T) for q, a in rows if q != T)
        if t_sup > f:
            return 9999
        d = f - t_sup

        Qprod = prod(q for q, _ in rows)
        known_A_divs = tuple(int(x) for x in cert.get("known_A_divs", ()))
        row_primes = {q for q, _ in rows}
        roots = [int(r) for r in cert["roots"]]
        assert len(roots) == len(set(roots))
        assert all(r not in row_primes and r not in ban_set and (D % r == 0 or r in pr) for r in roots)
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
        # An already forced non-root is safe: when its incoming edge is inactive
        # the recurrence simply drops its extra price. In net mode D still counts
        # its forced valuation. Ordinary Compose forests have a stricter contract.
        assert labels == set(roots) | owner.keys() and not set(roots) & owner.keys()
        assert all(parent in labels for parent in owner.values())
        label_prod = prod(labels)
        # Valuations outside the exact rows and the forest are additive across
        # distinct sigma sources. A factor already owed by D can receive more.
        U = X * label_prod
        blocks = []
        for p, a in rows:
            block = strip(sig(p, a), 2 * Qprod * label_prod)
            order = f + 1 if p == T and PrimeCheck.prime64(f + 1) else 1
            if block > 1:
                blocks.append((block, order, known_A_divs if p == T else ()))
        head_cof = int(cert.get("head_cof", 48))
        assert 0 <= head_cof <= 1024
        skip_set = set(preverified_skips)
        caps = tuple(q ** (a - val_p(A, q) + 1) for q, a in rows)
        local_sigma = lru_cache(maxsize=512)(sig)

        @cache
        def permitted(z, k):
            # Only absent primes have zero allowance. For a fixed component even a
            # partially filled valuation is legal, up to its remaining capacity.
            s = local_sigma(z, k)
            return gcd(s, ban_prod) == 1 and all(s % cap for cap in caps)

        def fixed_child(z, k):
            rows2 = rows + [(z, k)]
            x2, _, d2, con = exact_state(rows2, pr, ab)
            if con or x2 * d2 > B:
                return 2400
            roots2 = (set(roots) - {z}) | {q for q in labels - {z} if d2 % q == 0 or q in pr}
            owner2 = {q: p for q, p in owner.items() if q not in roots2 and q != z and p != z}
            if (z, k) == (3500201, 1) and 583367 not in dict(rows2):
                # sigma(3500201) = 2*3*583367. This part of the forest is
                # forced in the exact Euler child and gets its own price.
                assert d2 % 583367 == 0
                roots2.add(583367)
                owner2.pop(583367, None)
                for child, parent in EULER_3500201_EDGES:
                    if child not in roots2:
                        owner2.setdefault(child, parent)
            sub = dict(cert, roots=sorted(roots2), owner=sorted(owner2.items()))
            return self._verify_rgp_core(rows2, pr, ab, sub, skip_set, split_depth - 1)

        def replay_splits(candidates):
            for _, z, live in sorted(candidates)[:2]:
                for k in live:
                    try:
                        fixed_child(z, k)
                    except OpenRGP:
                        break
                else:
                    return True
            return False

        def higher_euler_price(z):
            _, _, order, b0 = rebate_info(z)
            rebate = T**(2 * b0)
            c = val_p(D, z)
            best = B + 1
            low = max(5, c)
            for k in range(low + (1 - low) % 4, E_CAP, 4):
                zk = z**k
                if X * (D // z**c) * zk > B or zk // rebate >= best:
                    break
                if k >= c and permitted(z, k):
                    w = zk // rebate if order and (k + 1) % order == 0 else zk
                    best = min(best, w)
            return best

        @cache
        def ak(q, k):
            ks = kids.get(q)
            if not ks:
                return ()
            return tuple(z for z in ks if ((k + 1) % z == 0 if q % z == 1 else pow(q, k + 1, z) == 1))

        @cache
        def owed(z):
            return val_p(D, z)

        @cache
        def activation(q, k):
            active = ak(q, k)
            s = local_sigma(q, k) if active else 1
            return tuple((z, owed(z) + val_p(s, z) if z in active else owed(z))
                         for z in kids.get(q, ()) if z in active or owed(z) or z in pr)

        @cache
        def cof(z, k):
            return strip(local_sigma(z, k), U)

        @cache
        def local_reb(z, need=0):
            ord_o, b0, _, _ = rebate_info(z)
            max_reb = T**(2 * b0) if b0 else 1
            best = B + 1
            low = max(2, need, owed(z))
            for k in range(low + low % 2, E_CAP, 2):
                if (z, k) in skip_set:
                    continue
                zk = z**k
                if zk // max_reb >= best:
                    return best
                if permitted(z, k):
                    if ord_o and (k + 1) % ord_o == 0:
                        w = zk // max_reb
                        assert w >= 1, f"Rebate underflow for ({z}, {k})"
                    else:
                        w = zk
                    val = w
                    for q, h in activation(z, k):
                        val *= local_reb(q, h)
                        if val >= best:
                            break
                    if val < best:
                        best = val
            return best

        def make_local_net(q_cap, valuation=None, hi=None):
            @cache
            def loc(z, need=0):
                c = owed(z)
                best = B + 1
                cnt = 0
                low = max(2, need, c)
                for k in range(low + low % 2, E_CAP, 2):
                    if (z, k) in skip_set:
                        continue
                    w = z**(k - c)
                    if w >= best:
                        return best
                    if permitted(z, k):
                        cnt += 1
                        if cnt <= head_cof and q_cap != -1:
                            cf = cof(z, k)
                            safe = q_cap == 0 or cf < q_cap
                            if not safe and valuation is not None:
                                order = k + 1 if PrimeCheck.prime64(k + 1) else 1
                                safe = no_linear_euler_divisor(cf, T**valuation, q_cap, hi, order)
                            if not safe:
                                cf = strip(cf, D)
                                safe = cf < q_cap or valuation is not None and no_linear_euler_divisor(
                                    cf, T**valuation, q_cap, hi, order
                                )
                            c_fac = cf if safe else 1
                        else:
                            c_fac = 1
                        val = w * c_fac
                        for q, h in activation(z, k):
                            val *= loc(q, h)
                            if val >= best:
                                break
                        if val < best:
                            best = val
                return best
            return loc

        def price_except_reb(z_cut):
            path = {z_cut}
            q = z_cut
            while q in owner:
                q = owner[q]
                path.add(q)

            @cache
            def comp(q, need=0):
                if q not in path:
                    return local_reb(q, need)
                if q == z_cut:
                    return 1
                ord_o, b0, _, _ = rebate_info(q)
                max_reb = T**(2 * b0) if b0 else 1
                best = B + 1
                low = max(2, need, owed(q))
                for k in range(low + low % 2, E_CAP, 2):
                    if (q, k) in skip_set:
                        continue
                    qk = q**k
                    if qk // max_reb >= best:
                        return best
                    if permitted(q, k):
                        if ord_o and (k + 1) % ord_o == 0:
                            w = qk // max_reb
                            assert w >= 1
                        else:
                            w = qk
                        val = w
                        for r, h in activation(q, k):
                            val *= comp(r, h)
                            if val >= best:
                                break
                        if val < best:
                            best = val
                return best
            return prod(comp(r) for r in roots)

        loc_net_full = make_local_net(0)

        def price_except_net_full(z_cut):
            path = {z_cut}
            q = z_cut
            while q in owner:
                q = owner[q]
                path.add(q)

            @cache
            def comp(q, need=0):
                if q not in path:
                    return loc_net_full(q, need)
                if q == z_cut:
                    return 1
                c = owed(q)
                best = B + 1
                cnt = 0
                low = max(2, c, need)
                for k in range(low + low % 2, E_CAP, 2):
                    if (q, k) in skip_set:
                        continue
                    w = q**(k - c)
                    if w >= best:
                        return best
                    if permitted(q, k):
                        cnt += 1
                        c_fac = cof(q, k) if cnt <= head_cof else 1
                        val = w * c_fac
                        for r, h in activation(q, k):
                            val *= comp(r, h)
                            if val >= best:
                                break
                        if val < best:
                            best = val
                return best
            return prod(comp(r) for r in roots)

        net = X * D * prod(loc_net_full(r) for r in roots)
        if h_eul and net > B:
            return floor10(net)
        M = prod(local_reb(r) for r in roots)
        if h_eul:
            val1 = X * (T**(2 * d)) * M
            best_v = max(val1, net)
            if best_v <= B:
                if split_depth:
                    candidates = []
                    for z in roots:
                        c = owed(z)
                        exterior = net // loc_net_full(z)
                        live = []
                        for k in range(max(2, c + c % 2), E_CAP, 2):
                            price = z**(k - c)
                            if exterior * price > B:
                                break
                            if (z, k) in skip_set or not permitted(z, k):
                                continue
                            extra = cof(z, k) * prod(loc_net_full(child, h) for child, h in activation(z, k))
                            if exterior * price * extra <= B:
                                live.append(k)
                                if len(live) > 6:
                                    break
                        if len(live) <= 6:
                            candidates.append((len(live), z, live))
                    if replay_splits(candidates):
                        return 2400
                raise OpenRGP(("fixed_euler", floor10(best_v)))
            return floor10(best_v)

        euler_nodes = sorted(z for z in labels if z % 4 == 1 and gcd(z + 1, ban_prod) == 1)
        legal_e1 = set()
        for z in euler_nodes:
            if not permitted(z, 1):
                continue
            if D % z == 0:
                xx, _, dd, con1 = exact_state(rows + [(z, 1)], pr, ab)
                if con1 or xx * dd > B:
                    continue
            legal_e1.add(z)

        # Case alpha >= 5 (Euler exponent >= 5)
        qbig = max(X * T**(2 * d) * M, net)
        qbig_witness = None
        for z in euler_nodes:
            reb = X * T**(2 * d) * price_except_reb(z) * higher_euler_price(z)
            exterior = X * D * price_except_net_full(z)
            c = owed(z)
            unrebated = exterior * z**max(0, 5 - c)
            case_bound = max(reb, unrebated)
            if case_bound <= B and split_depth:
                live = []
                low = max(5, c)
                for k in range(low + (1 - low) % 4, E_CAP, 4):
                    own = z**(k - c)
                    if exterior * own > B:
                        break
                    if not permitted(z, k):
                        continue
                    own *= strip(local_sigma(z, k), 2 * U)
                    own *= prod(loc_net_full(q, h) for q, h in activation(z, k))
                    if exterior * own <= B:
                        live.append(k)
                        if len(live) > 6:
                            break
                if len(live) <= 6 and replay_splits([(len(live), z, live)]):
                    case_bound = B + 1
            if case_bound < qbig:
                qbig, qbig_witness = case_bound, z
        failures = [("alpha>=5", floor10(qbig), qbig_witness)] if qbig <= B else []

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
            witness = None
            m = T**i
            Q = max(5, 2 * m - 1)
            # A short deterministic scan skips impossible values of the lower endpoint.
            for _ in range(24):
                if (Q not in row_primes and Q not in labels and Q not in ban_set
                    and (Q + 1) % (m * T) and gcd(Q + 1, ban_prod) == 1
                    and all((Q + 1) % cap for cap in caps)
                    and all(Q == p or Q % p for p in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31))):
                    break
                Q += 4 * m
            scale = X * T**(2 * (d - i)) * M
            out_l = Q * scale
            if out_l > B:
                cb = out_l
            else:
                cop = True
                for block, order, known in blocks:
                    excluded = prod(k for k in known if k < Q or k % 4 != 1 or (k + 1) % m)
                    block = strip(block, excluded)
                    if not no_linear_euler_divisor(block, m, Q, B // scale, order):
                        cop = False
                        break
                if cop:
                    if P_cached is None or X * D * Q * P_cached <= B:
                        loc_q = make_local_net(Q)
                        P_cached = prod(loc_q(r) for r in roots)
                    out_r = min(B + 1, X * D * Q * P_cached)
                    if out_r <= B:
                        loc_q = make_local_net(Q, i, B // scale)
                        out_r = min(B + 1, X * D * Q * prod(loc_q(r) for r in roots))
                else:
                    out_r = 0
                cb = max(out_l, out_r, net)
            for z in eul_by_i.get(i, ()):
                el = X * z * (T**(2 * (d - i))) * price_except_reb(z)
                if el > B:
                    ez = el
                else:
                    children = activation(z, 1)
                    el *= prod(local_reb(q, h) for q, h in children)
                    own = z**(1 - owed(z)) * strip(sig(z, 1), 2 * U)
                    own *= prod(loc_net_full(q, h) for q, h in children)
                    ez = max(el, X * D * own * price_except_net_full(z))
                if ez <= B and split_depth:
                    try:
                        fixed_child(z, 1)
                        ez = B + 1
                    except OpenRGP:
                        pass
                if ez < cb:
                    cb, witness = ez, z
            if cb <= B:
                failures.append((f"alpha=1,valuation={i}", floor10(cb), witness))
            if worst_a1 is None or cb < worst_a1:
                worst_a1 = cb
        if failures:
            if split_depth:
                forced = set(roots) | {q for q in labels if owed(q) or q in pr}
                edges = [(q, p) for q, p in owner.items() if q not in forced]
                C.validate_forest(st, sorted(forced), edges, head_cof, self.check_prime)
                forest = C.Forest(st, sorted(forced), edges, head_cof)
                ordinary = {q: forest.node(q, h, 0) for q, h in forest.c.items()}
                optional = {q: forest.node(q, h, 1) for q, h in forest.c.items()}
                baseline = forest.base * prod(ordinary.values())
                candidates = []
                for z, h in forest.c.items():
                    exterior = baseline // ordinary[z]
                    open_euler = min([exterior] + [exterior // ordinary[q] * v for q, v in optional.items() if q != z])
                    live = []
                    for k in range(h, E_CAP):
                        price = z**k
                        if open_euler * price > B:
                            break
                        if k % 2 and (k % 4 != 1 or z % 4 != 1):
                            continue
                        if (z, k) in skip_set or not permitted(z, k):
                            continue
                        other = exterior if k % 2 else open_euler
                        if other * price * strip(sig(z, k), 2 * forest.U) <= B:
                            live.append(k)
                            if len(live) > 6:
                                break
                    if len(live) <= 6:
                        candidates.append((len(live), z, live))
                if replay_splits(candidates):
                    return 2400
            raise OpenRGP(failures)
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
            try:
                return self.verify_rgp(rows, pr, ab, cert)
            except OpenRGP as gap:
                self.open_rgp.append(dict(rows=rows, present=pr, absent=ab, bounds=gap.args[0]))
                return 0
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
    ap.add_argument("--report", type=Path, help="Write candidate fiber results and any open RGP leaves")
    args = ap.parse_args()

    t0 = time.monotonic()
    bind_repo(args.repo)
    dom98, tail514, hist84, rem14 = verify_historical_84(args.repo)
    print(f"[1/5] Historical roster matches 84/98 (tail={tail514}, remaining14={rem14})", flush=True)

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

    assert set(doc["fibers"]) == {str(f) for f in rem14}
    target_fs = rem14 if args.fibers is None else sorted(set(args.fibers))
    if not target_fs or not set(target_fs) <= set(rem14):
        ap.error("--fibers must select at least one of the 14 candidate fibers")

    verified_new = []
    per_fiber = {}
    agg_stats = {
        "forest_leaves": 0, "rgp_leaves": 0, "splits": 0,
        "ban5": 0, "split35": 0, "conflicts": 0, "ecpp_verified": len(verified_ecpp),
    }
    all_used_primes = set()
    open_rgp = []

    if args.workers > 1:
        main_v = Key11x6Verifier({}, preverified_ecpp=verified_ecpp)
        jobs = []
        pending = {}
        fiber_min = {}
        fiber_meth = {}
        t_fibers = time.monotonic()

        def enqueue_sharded(f, rows, pr, ab, node, depth):
            m = node["method"]
            if m == "split" and depth == 0:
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
            assert not pr0
            if ab0 == (5,):
                certify_ban5(rows0, pr0, ())
            else:
                assert ab0 == () and pr0 == ()
            fiber_min[f] = 9999
            fiber_meth[f] = fcert["proof"]["method"]
            enqueue_sharded(f, rows0, pr0, ab0, fcert["proof"], 0)
        all_used_primes.update(main_v.used_primes)
        print(f"[4/5] Replaying {len(jobs)} independent certificate subtrees", flush=True)

        with ProcessPoolExecutor(
            max_workers=min(args.workers, len(jobs)),
            initializer=_init_node_worker,
            initargs=(str(args.repo), verified_ecpp),
        ) as ex:
            futs = [ex.submit(_verify_subnode_worker, j) for j in jobs]
            for fut in as_completed(futs):
                f, min_fl, st_f, up_f, gaps = fut.result()
                open_rgp.extend(gaps)
                if min_fl < fiber_min[f]:
                    fiber_min[f] = min_fl
                for k_s in ("forest_leaves", "rgp_leaves", "splits", "ban5", "split35", "conflicts"):
                    agg_stats[k_s] += st_f[k_s]
                all_used_primes.update(up_f)
                pending[f] -= 1
                if pending[f] == 0:
                    sec = round(time.monotonic() - t_fibers, 2)
                    if fiber_min[f]:
                        verified_new.append(f)
                    status = "VERIFIED" if fiber_min[f] else "OPEN"
                    per_fiber[f] = dict(min_floor=fiber_min[f], wall_seconds_from_phase4=sec, top_method=fiber_meth[f])
                    print(f"  [{status}] f={f:3d}: min_floor={fiber_min[f]:4d} method={fiber_meth[f]:12s} (t+{sec}s)", flush=True)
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
            assert not pr0
            if ab0 == (5,):
                certify_ban5(rows0, pr0, ())
            else:
                assert ab0 == () and pr0 == ()
            min_fl = verifier.verify_node(rows0, pr0, ab0, fcert["proof"])
            sec = round(time.monotonic() - tf, 2)
            if min_fl:
                verified_new.append(f)
            status = "VERIFIED" if min_fl else "OPEN"
            per_fiber[f] = dict(min_floor=min_fl, seconds=sec, top_method=fcert["proof"]["method"])
            print(f"  [{status}] f={f:3d}: min_floor={min_fl:4d} method={fcert['proof']['method']:12s} ({sec}s)", flush=True)
        for k_s in ("forest_leaves", "rgp_leaves", "splits", "ban5", "split35", "conflicts"):
            agg_stats[k_s] = verifier.stats[k_s]
        all_used_primes = verifier.used_primes
        open_rgp = verifier.open_rgp

    if args.strict_unused_ecpp and args.fibers is None:
        unused = verified_ecpp - all_used_primes
        assert not unused, f"Found {len(unused)} unused ECPP entries!"

    new_complete = sorted(verified_new) == rem14
    print(f"[4/5] Replayed {len(verified_new)}/{len(rem14)} new fibers; stats={agg_stats}", flush=True)

    frontier = json.loads((args.repo / "StudyDec02/Key11x16/OpenFrontier.json").read_bytes())
    assert frontier["KeyToShards"]["11,6"] == ["P11_I00002"]
    assert frontier["closed"] == 3039 and frontier["open"] == 33 and frontier["distinctKeys"] == 40
    if new_complete:
        assert hist84 | set(verified_new) == set(dom98) and not (hist84 & set(verified_new))
        print("[5/5] All 14 candidate fibers verified. Historical arithmetic requires separate replay.", flush=True)
    else:
        still = sorted(set(rem14) - set(verified_new))
        print(f"[5/5] Candidate fibers remaining or not selected: {still}", flush=True)

    summary = dict(
        key=[11, 6],
        T=T,
        tail=tail514,
        bundle=bundle_path.name,
        bundle_sha256=b_sha,
        historical_roster=84,
        new_closed=verified_new,
        all_candidate_fibers_closed=new_complete,
        open_rgp=open_rgp,
        stats=agg_stats,
        per_fiber=per_fiber,
        elapsed_seconds=round(time.monotonic() - t0, 2),
    )
    if args.report:
        args.report.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    display = dict(summary, open_rgp=len(open_rgp))
    print("SUMMARY_JSON:", json.dumps(display))
    if open_rgp:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
