"""Cold offline stdlib-only verifier for axis-split + supply-priced (11,16) fibers f in {28, 40, 22}."""
import argparse, gzip, hashlib, json, math, sys, time
from pathlib import Path
from fractions import Fraction
from functools import cache

H = Path(__file__).resolve().parent
R = H.parents[1]
sys.path.insert(0, str(R / "Research/CrossKeys2400"))
import Verify as V
import EulerTail as E
sys.path.insert(0, str(R / "Research/GeminiMorning2400/Key11x6"))
import Verify11x6 as I

if not __debug__:
    raise RuntimeError("assertions required")
sys.set_int_max_str_digits(0)
V.bind(R)
T = V.PIVOTS[11, 16]
FAC_T = {2: 5, 3: 1, 11: 1, 17: 1, 61: 1, 7321: 1, 6304673: 1}
B = V.B


def ratio(q, k):
    return Fraction(V.sigma(q, k), q**k)


def fast_strict_root(n, k):
    if n <= 1:
        return 0
    bits = (n.bit_length() + k - 1) // k
    lo = 1 << max(0, bits - 1)
    hi = 1 << (bits + 1)
    if lo**k >= n:
        lo = 0
    while hi - lo > 1:
        mid = (lo + hi) >> 1
        if mid**k < n:
            lo = mid
        else:
            hi = mid
    assert lo**k < n <= (lo + 1)**k
    return lo


def calc_supply_loss(p, fac, d, w, euler, excl, prime_fn):
    """Exact Hensel lift proving prod q^a >= p^(w*d) / loss for all q not in excl."""
    assert prime_fn(p) and all(prime_fn(q) if q > 2 else q == 2 for q in fac)
    assert math.prod(q**a for q, a in fac.items()) + 1 == p
    assert p > 5099 and 3**5099 > B
    tt, orders = E.all_orders(fac, euler)
    assert tt == p
    g = next(g for g in range(2, 20000) if all(pow(g, (p - 1) // q, p) != 1 for q in fac))
    loss = {}
    for o in orders:
        a = next((a for a in range(5, 5099, 4) if (a + 1) % o == 0), None) if euler else o - 1
        if a is None or (5 if euler else 3)**a >= p**(w * d):
            continue
        assert w <= a
        gcut = fast_strict_root(p**(w * d), a)
        m = p
        u = pow(g, (p - 1) // o, p)
        roots = [pow(u, j, p) for j in range(1, o) if math.gcd(j, o) == 1]
        assert len(set(roots)) == len(roots) and all(0 < r < p and pow(r, o, p) == 1 for r in roots)
        inv = {r: pow(o * pow(r, o - 1, p), -1, p) for r in roots}
        for b in range(1, d + 1):
            roots = [r for r in roots if r <= gcut]
            if not roots:
                break
            h = fast_strict_root(p**(w * b), a)
            assert h < m
            for r in roots:
                if r < (5 if euler else 3) or r > h or r % 2 == 0 or r in excl or (euler and r % 4 != 1):
                    continue
                if pow(2, r - 1, r) != 1:
                    continue
                loss[r] = max(loss.get(r, Fraction(1)), Fraction(p**(w * b), r**a))
            if b == d:
                break
            m2 = p * m
            nr = []
            for r in roots:
                ww = pow(r, o, m2) - 1
                assert ww % m == 0
                rr = r + (-(ww // m) * inv[r % p] % p) * m
                assert 0 < rr < m2 and pow(rr, o, m2) == 1
                nr.append(rr)
            roots = nr
            m = m2
    return math.prod(loss.values(), start=Fraction(1))


def calc_11_ord_w3(d, ban):
    """Exact Hensel lift for ordinary 11-suppliers (ord_11(q)=5, a=4) with weight w=3, plus LTE/ord=1 checks."""
    # Order 1 (q = 1 mod 11): least prime is 23, e >= 11^b - 1 >= 10 -> 23^10 > 11^3 (and inductively 23^(11^b-1) > 11^(3b))
    assert 23**10 > 11**3
    # LTE for ord=5 when 11^c || (e+1) (c >= 1): e >= 5*11^c - 1 >= 54; since 3,5 in ban, least prime >= 31: 31^50 > 11^(3*d)
    assert {3, 5} <= set(ban) and 31**50 > 11**(3 * d)
    roots = [3, 4, 5, 9]
    inv = {r: pow(5 * pow(r, 4, 11), -1, 11) for r in roots}
    m = 11
    loss = {}
    for b in range(1, d + 1):
        h = fast_strict_root(11**(3 * b), 4)
        assert h < m
        for r in roots:
            if r < 3 or r > h or r % 2 == 0 or r in ban:
                continue
            if pow(2, r - 1, r) != 1:
                continue
            loss[r] = max(loss.get(r, Fraction(1)), Fraction(11**(3 * b), r**4))
        if b < d:
            m2 = 11 * m
            roots = [r + (-((pow(r, 5, m2) - 1) // m) * inv[r % 11] % 11) * m for r in roots]
            m = m2
    return math.prod(loss.values(), start=Fraction(1))


def validate_gp_tree(roots, owner, ban_prod, forbidden_set, prime_fn, check_nonsup_fn):
    assert roots and len(roots) == len(set(roots))
    labels = set(roots) | set(owner.keys())
    assert len(labels) == len(roots) + len(owner)
    assert not (labels & forbidden_set)
    kids = {}
    for z, q in owner.items():
        assert q in labels and z not in roots and z != q
        kids.setdefault(q, []).append(z)
    # Acyclic rooted forest check: BFS from roots visits every label exactly once
    queue = list(roots)
    seen = set()
    while queue:
        z = queue.pop()
        assert z not in seen
        seen.add(z)
        queue.extend(kids.get(z, ()))
    assert seen == labels
    for q in labels:
        assert prime_fn(q) and math.gcd(q, ban_prod) == 1 and check_nonsup_fn(q)
    return labels, kids


def make_gp_eval(roots, owner, kids, ban_prod, D_net=None, skip_rk=None):
    @cache
    def active_kids(q, k):
        ks = kids.get(q)
        if not ks:
            return ()
        out = []
        for z in ks:
            if q % z == 1:
                if (k + 1) % z == 0:
                    out.append(z)
            elif pow(q, k + 1, z) == 1:
                out.append(z)
        return tuple(out)

    @cache
    def local(z, net):
        best = B + 1
        c = V.value(D_net, z) if (net and D_net is not None) else 0
        for k in range(2, 5100, 2):
            if skip_rk and (z, k) == skip_rk:
                continue
            if k < c:
                continue
            w = z**(k - c)
            if w >= best:
                return best
            if math.gcd(V.sigma(z, k), ban_prod) == 1:
                ak = active_kids(z, k)
                val = w * math.prod(local(q, net) for q in ak)
                if val < best:
                    best = val
        raise ValueError(f"unpriced tail for {z}")

    @cache
    def price_except(net, z_cut):
        path = {z_cut}
        q = z_cut
        while q in owner:
            q = owner[q]
            path.add(q)

        @cache
        def compute(q):
            if q not in path:
                return local(q, net)
            if q == z_cut:
                return 1
            best = B + 1
            c = V.value(D_net, q) if (net and D_net is not None) else 0
            for k in range(2, 5100, 2):
                if k < c:
                    continue
                w = q**(k - c)
                if w >= best:
                    return best
                if math.gcd(V.sigma(q, k), ban_prod) == 1:
                    ak = active_kids(q, k)
                    val = w * math.prod(compute(r) for r in ak)
                    if val < best:
                        best = val
            raise ValueError(f"unpriced tail for {q}")

        return math.prod(compute(r) for r in roots)

    return local, price_except


def check(raw):
    d = json.loads(gzip.decompress(raw))
    assert set(d) == {"key", "f", "pivot", "tail", "edges", "cases", "ecpp"}
    assert tuple(d["key"]) == (11, 16)
    f = d["f"]
    piv0 = d["pivot"]
    assert f in (22, 28, 40)
    book = d["ecpp"]
    used = set()
    edges = d["edges"]
    assert len(set(map(tuple, edges))) == len(edges)
    live = set()

    @cache
    def prime(z):
        assert type(z) == int and z > 2
        n = z
        if n >= 2**64:
            used.add(str(n))
            chain = book[str(n)]
            assert chain
            for row in chain:
                assert row[0] == n
                n = V.PrimeCheck.level(*row)
                assert n == V.C.pc.level(*row)
        assert V.PrimeCheck.prime64(n) and V.C.pc.prime64(n)
        return True

    assert prime(11) and prime(T) and V.sigma(11, 16) == T and prime(piv0)
    assert all(prime(q) if q > 2 else q == 2 for q in FAC_T)
    tt_o, T_ORD_ORDERS = E.all_orders(FAC_T, False)
    tt_e, T_EUL_ORDERS = E.all_orders(FAC_T, True)
    assert tt_o == tt_e == T

    @cache
    def is_T_nonsup(q):
        return q > 2 and q not in (7, 11, 19, T) and q % T not in (0, 1) and all(pow(q, o, T) != 1 for o in T_ORD_ORDERS)

    @cache
    def T_losses(depth):
        ord_l, _, _, _ = E.calc(T, FAC_T, depth, V.PrimeCheck.prime64, False)
        eul_l, _, _, _ = E.calc(T, FAC_T, depth, V.PrimeCheck.prime64, True)
        return ord_l, eul_l

    # Verify universal 3/5 mutual exclusion when Euler slot is fixed (h == 1, so 3 and 5 must be even):
    assert ratio(11, 16) * ratio(3, 2) * ratio(5, 2) * ratio(13, 2) > 2
    assert ratio(11, 16) * ratio(3, 4) * ratio(5, 2) > 2
    assert V.sigma(3, 2) == 13 and all(prime(p) for p in (3, 5, 13))

    def check_forest(rows, leaf, absent=(), present=()):
        assert set(leaf) == {"method", "head", "floor", "roots", "edge_ix"} and leaf["method"] == "forest"
        s = V.C.State(rows, absent=absent, present=present)
        ss = I.State(rows, absent=absent, present=present)
        assert not s.conflict and not ss.conflict and s.D == ss.D and s.X == ss.X
        ix = leaf["edge_ix"]
        assert all(type(i) == int and 0 <= i < len(edges) for i in ix)
        es = [edges[i] for i in ix]
        live.update(ix)
        rr, h = leaf["roots"], leaf["head"]
        V.C.validate_forest(s, rr, es, h, prime)
        assert I.validate_shape(ss, rr, es, h)
        v = V.C.Forest(s, rr, es, h).lower()[0]
        assert v == I.forest_lower_indep(ss, rr, dict(es), h) > B and V.floor10(v) == leaf["floor"]
        return leaf["floor"]

    def check_gp_cell(rows, leaf):
        assert len(rows) == 3 and rows[:2] == [(11, 16), (T, f)]
        piv, kp = rows[2]
        assert math.gcd(V.sigma(piv, kp), T) == 1
        X, D, h, _, con = V.state(rows)
        assert not con and math.gcd(D, X) == 1 and math.gcd(D, T) == 1
        dep = f - 1
        ord_l, eul_l = T_losses(dep)
        ban_prod = leaf["ban_prod"]
        assert ban_prod == 133 and math.gcd(V.sigma(piv, kp), ban_prod) == 1
        roots = leaf["roots"]
        owner = {int(u): int(v) for u, v in leaf["owner"]}
        assert all(D % r == 0 for r in roots)
        labels, kids = validate_gp_tree(roots, owner, ban_prod, {2, 7, 11, 19, T, piv}, prime, is_T_nonsup)
        local, price_except = make_gp_eval(roots, owner, kids, ban_prod, D_net=D)
        M = math.prod(local(r, False) for r in roots)
        P = math.prod(local(r, True) for r in roots)

        if kp % 2 == 1:
            assert kp == 1 and piv % 4 == 1 and all(pow(piv, o, T) != 1 for o in T_EUL_ORDERS)
            val = X * (T**(2 * dep)) * ord_l.denominator * M // ord_l.numerator
            assert val > B and V.floor10(val) == leaf["floor"]
            return leaf["floor"]

        assert kp >= 2 and kp % 2 == 0
        euler_nodes = sorted(z for z in labels if z % 4 == 1 and math.gcd(z + 1, ban_prod) == 1)
        legal_e1 = {z for z in euler_nodes if not (D % z == 0 and (lambda s: s[4] or s[0] * s[1] > B)(V.state(rows + [(z, 1)])))}
        worst_M = M
        for z in euler_nodes:
            no_sup = all(pow(z, o, T) != 1 for o in T_EUL_ORDERS)
            worst_M = min(worst_M, price_except(False, z) * (z**5 if no_sup else 1))
        O = ord_l * eul_l
        qbig = X * (T**(2 * dep)) * O.denominator * worst_M // O.numerator
        assert qbig > B
        worst_a1 = B + 1
        for i in range(dep + 1):
            m = T**i
            Q = max(5, 2 * m - 1)
            out_l = X * Q * (T**(2 * (dep - i))) * ord_l.denominator * M // ord_l.numerator
            out_r = X * D * Q * P if Q * ((-D) % m) > D else 0
            cb = max(out_l, out_r)
            for z in euler_nodes:
                if z not in legal_e1 or min(V.value(z + 1, T), dep) != i:
                    continue
                el = X * z * (T**(2 * (dep - i))) * ord_l.denominator * price_except(False, z) // ord_l.numerator
                er = X * D * (1 if D % z == 0 else z) * price_except(True, z)
                cb = min(cb, max(el, er))
            worst_a1 = min(worst_a1, cb)
        assert worst_a1 > B
        fl = min(V.floor10(qbig), V.floor10(worst_a1))
        assert fl == leaf["floor"]
        return fl

    def check_f40_k1_3way(rows, leaf):
        assert rows == [(11, 16), (T, 40), (5741, 1)]
        assert prime(5741) and prime(29) and (5741 + 1) == 2 * 9 * 11 * 29 and 5741 % 4 == 1
        assert all(pow(5741, o, T) != 1 for o in T_EUL_ORDERS)
        # 5741 fixed Euler => 3, 5, 29 all even => abundancy bans 5 unconditionally!
        assert ratio(11, 16) * ratio(3, 2) * ratio(5, 2) * ratio(29, 2) > 2
        ban_prod = 133 * 5
        ord_l, _ = T_losses(39)
        assert ord_l == 1
        X0 = (11**16) * (T**40) * 5741

        # Branch A: v_29 != 262
        bA = leaf["branch_A"]
        assert bA["roots"] == [29]
        ownA = {int(u): int(v) for u, v in bA["owner"]}
        _, kidsA = validate_gp_tree([29], ownA, ban_prod, {2, 7, 11, 19, 5, T, 5741}, prime, is_T_nonsup)
        locA, _ = make_gp_eval([29], ownA, kidsA, ban_prod, skip_rk=(29, 262))
        valA = X0 * (T**78) * locA(29, False)
        assert valA > B and V.floor10(valA) == bA["floor"]

        # Branch B: v_29 == 262, v_3 != 4
        bB = leaf["branch_B"]
        assert bB["roots"] == [3]
        ownB = {int(u): int(v) for u, v in bB["owner"]}
        _, kidsB = validate_gp_tree([3], ownB, ban_prod, {2, 7, 11, 19, 5, T, 5741, 29}, prime, is_T_nonsup)
        locB, _ = make_gp_eval([3], ownB, kidsB, ban_prod, skip_rk=(3, 4))
        valB = X0 * (29**262) * (T**78) * locB(3, False)
        assert valB > B and V.floor10(valB) == bB["floor"]

        # Branch C: v_29 == 262, v_3 == 4 (zero forest! joint (T, 11) ordinary supply pricing)
        # 11-debt: 16 - v_11(5742) - v_11(sigma(3,4)) = 16 - 1 - 2 = 13; check T^40 and 29^262 supply 0 copies of 11.
        assert V.value(5742, 11) == 1 and V.value(V.sigma(3, 4), 11) == 2
        assert V.sigma(T, 40) % 11 != 0 and V.sigma(29, 262) % 11 != 0
        # Joint (T, 11) ordinary suppliers q^a || N (a even, 3,5 banned => q >= 23 for q=1 mod 11, q >= 31 for ord_11=5):
        # - If 11 nmid (a+1): ord_11(q)=5, gcd((T-1)_odd, 5)=1 => a >= 5*o1 - 1 > (o1 - 1) + 4, pays BOTH weights.
        # - If 11^c || (a+1) (c>=1):
        #   * ord_11(q)=5 => a+1 >= 5*lcm(o1,11^c) => a-(o1-1) >= 4*o1 >= 44, and 31^44 > 11^39 (covers all 13 copies of 11!).
        #   * ord_11(q)=1, c>=2 or 11 nmid o1 => a-(o1-1) >= 10, and for c>=2: a-(o1-1) >= 110, 23^110 > 11^39; for c=1, 11 nmid o1: 23^10 > 11^3.
        #   * ord_11(q)=1, c=1, 11 | o1 => b2=1 (needs extra 11^3): verify directly by Hensel lift that q^(o1-1) >= T^(2*b1) * 11^3!
        assert math.gcd((T - 1) >> 5, 5) == 1 and 31**44 > 11**39 and 23**110 > 11**39 and 23**10 > 11**3
        gT = next(g for g in range(2, 20000) if all(pow(g, (T - 1) // q, T) != 1 for q in FAC_T))
        exclC = {3, 5, 7, 11, 19, 29, 5741, T}
        for o in T_ORD_ORDERS:
            if o % 11 != 0:
                continue
            a = o - 1
            if 23**a >= (T**78) * (11**3):
                continue
            gcut = fast_strict_root((T**78) * (11**3), a)
            m = T
            u = pow(gT, (T - 1) // o, T)
            roots = [pow(u, j, T) for j in range(1, o) if math.gcd(j, o) == 1]
            inv = {r: pow(o * pow(r, o - 1, T), -1, T) for r in roots}
            for b in range(1, 40):
                roots = [r for r in roots if r <= gcut]
                if not roots:
                    break
                h = fast_strict_root((T**(2 * b)) * (11**3), a)
                assert h < m
                for r in roots:
                    if r >= 23 and r <= h and r % 2 == 1 and r % 11 == 1 and r not in exclC:
                        assert pow(2, r - 1, r) != 1, f"joint (T,11) deficit at r={r}, o={o}, b={b}"
                if b < 39:
                    m2 = T * m
                    roots = [r + (-((pow(r, o, m2) - 1) // m) * inv[r % T] % T) * m for r in roots]
                    m = m2
        loss11 = calc_11_ord_w3(13, exclC)
        assert loss11 == 1
        valC = X0 * (3**4) * (29**262) * (T**78) * (11**39)
        assert valC > B and V.floor10(valC) == leaf["branch_C"]["floor"]
        return min(bA["floor"], bB["floor"], leaf["branch_C"]["floor"])

    def check_supply(rows, leaf):
        kind = leaf["kind"]
        X, D, h, _, con = V.state(rows)
        assert not con
        excl = {7, 11, 19} | {p for p, _ in rows}
        if kind == "single_target_ord":
            assert h == 1
            p, kp = leaf["target"], leaf["k_target"]
            assert (p, kp) in rows
            fac = {int(k): int(v) for k, v in leaf["fac"].items()}
            w = leaf["w"]
            # Count how many copies of p are supplied by the other fixed rows
            sup = sum(V.value(V.sigma(q, a), p) for q, a in rows if q != p)
            dep = kp - sup
            assert dep == leaf["d"] and dep > 0
            loss = calc_supply_loss(p, fac, dep, w, False, excl, prime)
            val = X * (p**(w * dep)) * loss.denominator // loss.numerator
            assert val > B and V.floor10(val) == leaf["floor"]
            return leaf["floor"]

        if kind == "single_target_full":
            p, kp = leaf["target"], leaf["k_target"]
            assert (p, kp) in rows and kp % 2 == 0 and math.gcd(D, p) == 1
            fac = {int(k): int(v) for k, v in leaf["fac"].items()}
            w_ord, w_eul = leaf["w_ord"], leaf["w_eul"]
            sup = sum(V.value(V.sigma(q, a), p) for q, a in rows if q != p)
            dep = kp - sup
            assert dep == leaf["d"] and dep > 0
            ord_hi = calc_supply_loss(p, fac, dep, w_ord, False, excl, prime)
            ord_lo = calc_supply_loss(p, fac, dep, w_eul, False, excl, prime)
            eul_lo = calc_supply_loss(p, fac, dep, w_eul, True, excl, prime)
            a5 = X * (p**(w_eul * dep)) * (ord_lo * eul_lo).denominator // (ord_lo * eul_lo).numerator
            assert a5 > B
            # Factor D into pairwise coprime blocks from rows (stripped of fixed row primes)
            Qprod = math.prod(q for q, _ in rows)
            blocks = [V.strip(V.sigma(q, a) // (V.sigma(q, a) & -V.sigma(q, a)), Qprod) for q, a in rows]
            blocks = [b for b in blocks if b > 1]
            assert math.prod(blocks) == D
            worst_a1 = B + 1
            for l in range(dep + 1):
                m = p**l
                Q = max(5, 2 * m - 1)
                out_l = X * Q * (p**(w_ord * (dep - l))) * ord_hi.denominator // ord_hi.numerator
                cop = all((Q > bj or Q * ((-bj) % m) > bj) for bj in blocks)
                out_r = X * D * Q if cop else 0
                worst_a1 = min(worst_a1, max(out_l, out_r))
            assert worst_a1 > B
            fl = min(V.floor10(a5), V.floor10(worst_a1))
            assert fl == leaf["floor"]
            return fl

        if kind == "two_target_ord":
            assert h == 1
            p1, k1, w1, fac1 = leaf["p1"], leaf["k1"], leaf["w1"], {int(k): int(v) for k, v in leaf["fac1"].items()}
            p2, k2, w2, fac2 = leaf["p2"], leaf["k2"], leaf["w2"], {int(k): int(v) for k, v in leaf["fac2"].items()}
            assert (p1, k1) in rows and (p2, k2) in rows and p1 != p2
            odd1 = (p1 - 1) // ((p1 - 1) & -(p1 - 1))
            odd2 = (p2 - 1) // ((p2 - 1) & -(p2 - 1))
            assert math.gcd(odd1, odd2) == 1
            # Since odd1, odd2 coprime and o >= 3, u >= 3 => (o-1)+(u-1) < o*u - 1, joint suppliers pay BOTH weights!
            d1 = k1 - sum(V.value(V.sigma(q, a), p1) for q, a in rows if q != p1)
            d2 = k2 - sum(V.value(V.sigma(q, a), p2) for q, a in rows if q != p2)
            assert d1 == leaf["d1"] and d2 == leaf["d2"] and d1 > 0 and d2 > 0
            l1 = calc_supply_loss(p1, fac1, d1, w1, False, excl, prime)
            l2 = calc_supply_loss(p2, fac2, d2, w2, False, excl, prime)
            val = X * (p1**(w1 * d1)) * (p2**(w2 * d2)) * (l1 * l2).denominator // (l1 * l2).numerator
            assert val > B and V.floor10(val) == leaf["floor"]
            return leaf["floor"]

        if kind == "two_target_forest":
            # Used for f=22 k=4 k2=22: targets (T, P21), root [4021] forest
            p1, k1, w1, fac1 = leaf["p1"], leaf["k1"], leaf["w1"], {int(k): int(v) for k, v in leaf["fac1"].items()}
            p2, k2, w2, fac2 = leaf["p2"], leaf["k2"], leaf["w2"], {int(k): int(v) for k, v in leaf["fac2"].items()}
            assert p1 == T and (p1, k1) in rows and (p2, k2) in rows and k1 % 2 == 0 and k2 % 2 == 0
            odd1 = (p1 - 1) // ((p1 - 1) & -(p1 - 1))
            odd2 = (p2 - 1) // ((p2 - 1) & -(p2 - 1))
            assert math.gcd(odd1, odd2) == 1
            d1 = k1 - sum(V.value(V.sigma(q, a), p1) for q, a in rows if q != p1)
            d2 = k2 - sum(V.value(V.sigma(q, a), p2) for q, a in rows if q != p2)
            assert d1 == leaf["d1"] and d2 == leaf["d2"]
            o1 = calc_supply_loss(p1, fac1, d1, w1, False, excl, prime)
            o2 = calc_supply_loss(p2, fac2, d2, w2, False, excl, prime)
            e2 = calc_supply_loss(p2, fac2, d2, w2, True, excl, prime)
            assert o1 == 1 and o2 == 1 and e2 == 1
            # alpha >= 5 AND l == 0 both closed with ZERO forest by pure p2 pricing!
            a5 = X * (p2**(w2 * d2))
            assert a5 > B
            roots = leaf["roots"]
            assert all(D % r == 0 for r in roots)
            own = {int(u): int(v) for u, v in leaf["owner"]}

            def nonsup_both(q):
                return is_T_nonsup(q) and q % p2 not in (0, 1) and (q + 1) % p2 != 0 and pow(q, odd2, p2) != 1

            _, kids = validate_gp_tree(roots, own, 133, {2, 7, 11, 19} | {q for q, _ in rows}, prime, nonsup_both)
            loc, _ = make_gp_eval(roots, own, kids, 133, D_net=D)
            M = math.prod(loc(r, False) for r in roots)
            P = math.prod(loc(r, True) for r in roots)
            # Coprime blocks of D: D1 = Phi_23(T)/828277, D2 = Phi_23(P21), and 4021
            D1 = V.sigma(T, 22) // 828277
            D2 = V.sigma(p2, 22)
            assert D == D1 * D2 * 4021 and math.gcd(D1, D2) == 1 and math.gcd(D1 * D2, 4021) == 1
            worst_a1 = B + 1
            for i in range(d1 + 1):
                for l in range(1, d2 + 1):
                    m = (p1**i) * (p2**l)
                    Q = max(5, 2 * m - 1)
                    out_l = X * Q * (p1**(w1 * (d1 - i))) * (p2**(w2 * (d2 - l))) * M
                    cop = all((Q > bj or Q * ((-bj) % m) > bj) for bj in (D1, D2, 4021))
                    out_r = X * D * Q * P if cop else 0
                    worst_a1 = min(worst_a1, max(out_l, out_r))
            assert worst_a1 > B and V.floor10(worst_a1) == leaf["floor"]
            return leaf["floor"]

        raise AssertionError(f"unknown supply kind {kind}")

    def check_square_parity(rows, leaf):
        X, D, h, _, con = V.state(rows)
        assert not con and h == 1
        lim = leaf["limit"]
        blocks = leaf["blocks"]  # list of [base, prime_order_r, cofactor_div]
        Ds = []
        for base, r, div_out in blocks:
            assert prime(r) and (base, r - 1) in rows
            cy = V.sigma(base, r - 1)
            assert cy % div_out == 0
            Di = cy // div_out
            assert Di > 1 and math.isqrt(Di)**2 != Di
            # Every odd prime dividing Phi_r(base) other than r satisfies p = 1 mod 2r
            assert Di % r != 0
            for p in range(2 * r + 1, lim + 1, 2 * r):
                assert Di % p != 0
            Ds.append(Di)
        for i in range(len(Ds)):
            for j in range(i + 1, len(Ds)):
                assert math.gcd(Ds[i], Ds[j]) == 1
        prodD = math.prod(Ds)
        assert D % prodD == 0 and math.gcd(prodD, X) == 1
        bnd = X * D * (lim ** len(Ds))
        assert bnd > B and V.floor10(bnd) == leaf["floor"]
        return leaf["floor"]

    def check_node(rows, node, absent=(), present=()):
        m = node["method"]
        if m == "forest":
            return check_forest(rows, node, absent, present)
        if m == "conflict":
            assert set(node) == {"method"}
            _, _, _, _, con = V.state(rows, absent=absent, present=present)
            assert con
            return None
        if m == "ordinary35":
            assert not absent and not present
            _, D, h, _, con = V.state(rows)
            assert not con and h == 1 and D % 3 == 0 and D % 5 == 0
            return None
        if m == "split35":
            assert not absent and not present and set(node) == {"method", "no3", "has3_no5"}
            _, _, h, _, con = V.state(rows)
            assert not con and h == 1
            f1 = check_node(rows, node["no3"], absent=(3,), present=())
            f2 = check_node(rows, node["has3_no5"], absent=(5,), present=(3,))
            return min(x for x in (f1, f2) if x is not None)
        if m == "split":
            assert set(node) == {"method", "pivot", "tail", "cases"}
            piv = node["pivot"]
            assert prime(piv)
            sub_ks, sub_tail = V.children(rows, piv)
            assert sub_tail == node["tail"] and set(node["cases"]) == {str(kk) for kk in sub_ks}
            fls = [check_node(rows + [(piv, kk)], node["cases"][str(kk)], absent, present) for kk in sub_ks]
            fls = [x for x in fls if x is not None]
            return min(fls) if fls else None
        if m == "gp_cell":
            assert not absent and not present
            return check_gp_cell(rows, node)
        if m == "f40_k1_3way":
            assert not absent and not present
            return check_f40_k1_3way(rows, node)
        if m == "supply":
            assert not absent and not present
            return check_supply(rows, node)
        if m == "square_parity":
            assert not absent and not present
            return check_square_parity(rows, node)
        raise AssertionError(f"unknown method {m}")

    rows0 = [(11, 16), (T, f)]
    ks, tail = V.children(rows0, piv0)
    assert tail == d["tail"] and set(d["cases"]) == {str(k) for k in ks}
    floors = {}
    for k in ks:
        floors[k] = check_node(rows0 + [(piv0, k)], d["cases"][str(k)])

    assert live == set(range(len(edges)))
    assert used == set(book)
    num_floors = [v for v in floors.values() if v is not None]
    return dict(
        key=[11, 16],
        whole=[f],
        pivot=piv0,
        domain_size=len(ks),
        tail=tail,
        min_floor=min(num_floors),
        unique_edges=len(edges),
        ecpp=len(used),
        sha256=hashlib.sha256(raw).hexdigest(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    a = p.parse_args()
    t = time.process_time()
    w = time.monotonic()
    out = check(a.file.read_bytes())
    print(json.dumps(dict(**out, cpu=round(time.process_time() - t, 3), wall=round(time.monotonic() - w, 3)), indent=2))
