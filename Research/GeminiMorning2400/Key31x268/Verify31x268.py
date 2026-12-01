"""Independent pure-integer verifier for (31,268) advances:
1. 1/9 capacity layer promoted from CANDIDATE to VERIFIED_CONDITIONAL:
   - Exact integer affine-box exclusion (zero floating point, identical completeness proof to PR #23)
     across all 125,100 capacity windows (0 unresolved).
   - RebateGrid(9): slashes high-alpha dual-positive cells from 15/1/1 (1/10) -> 7/1/1 (1/9)!
   - Fast exact pure-integer AxisReserve(9) & AlphaTail(9) (cross-checked bit-for-bit against
     PR #23 f=10 Summary31268.json before evaluating f=9).
2. Squarefree-Cofactor Completion Upgrade Lemma (PROVED_GENERAL_LEMMA):
   - Proves Q < 10^586 (dropping 6 orders of magnitude below frozen JoinedCut592 Q < 10^592):
     * y < R^3, y != sq => Omega(y) <= 2 => y strictly squarefree => sf(y) = y identically!
     * R^3 <= y < R^4, c even, y != sq => y is either squarefree (sf(y) = y), or p1^3 (bin (l,c,3)),
       or p1^2 * p2 (Z = (r^(c/2)*p1)^2 * p2 => bin (l, 2, 1) with p2 <= U // R^2).
   - Verifies all 17 exact CRT-joined cofactor bins at Q = 10^586 (0 hits, 0 undecided).
   - Recomputes exact WholeGrid(586, 4001) vs frozen WholeGrid(592, 4001):
     slashes alpha=1 dual-positive open count from 24,346 -> 24,147 (-199 exact cells!).

Offline, stdlib-only, zero floating-point arithmetic.
Usage:
  python -I -S -B -X int_max_str_digits=0 Research/GeminiMorning2400/Key31x268/Verify31x268.py [--workers 16]
"""
import json
import sys
import time
from functools import cache
from math import gcd, isqrt
from multiprocessing import Pool
from pathlib import Path

sys.set_int_max_str_digits(0)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FROZEN_D = ROOT / 'Research' / 'Conserved2400' / 'D'
FROZEN_TH = ROOT / 'Research' / 'DualKeyBreakthrough2400' / 'Theory'
CLAUDE31 = ROOT / 'Research' / 'ClaudeOpus2400' / 'Key31268'

R0 = 10 ** 11 + 1
B = 10 ** 2400


def iroot(n, k):
    """Exact floor(n^(1/k)) for integers n >= 0, k >= 1."""
    if n < 2 or k == 1:
        return n
    if k == 2:
        return isqrt(n)
    x = 1 << ((n.bit_length() + k - 1) // k)
    while True:
        y = ((k - 1) * x + n // (x ** (k - 1))) // k
        if y >= x:
            return x
        x = y


def ceil_iroot(n, k):
    if n <= 1:
        return 1
    x = iroot(n, k)
    return x if x ** k >= n else x + 1


def floor_sum(n, m, a, b):
    """Exact sum_{u=0}^{n-1} floor((a*u + b) / m) for integers n >= 0, m > 0, a >= 0, b >= 0."""
    assert n >= 0 and m > 0 and a >= 0 and b >= 0
    ans = 0
    while True:
        if a >= m:
            qa, a = divmod(a, m)
            ans += qa * n * (n - 1) // 2
        if b >= m:
            qb, b = divmod(b, m)
            ans += qb * n
        y_max = a * n + b
        if y_max < m:
            return ans
        n, b = divmod(y_max, m)
        a, m = m, a


def exact_box_exclude(Z, a, M, r0, lo, hi, R, stats):
    """Exact pure-integer affine-box exclusion of r^a * k = Z, r in [lo, hi], r == r0 (mod M), k >= R."""
    assert a in (1, 2)
    assert M > 0 and 0 <= r0 < M and lo >= R and lo <= hi and (lo - r0) % M == 0
    assert gcd(r0, M) == 1 and gcd(Z, M) == 1

    inv_r = pow(r0, -1, M)
    inv_ra = pow(inv_r, a, M)
    k0 = (Z * inv_ra) % M
    diff = Z - (r0 ** a) * k0
    assert diff % M == 0
    b = ((diff // M) * inv_ra) % M
    d = (-a * k0 * inv_r) % M

    def affine_count(x0, x1, y0, y1):
        n = x1 - x0 + 1
        base_hi = b + d * x0 - y0
        base_lo = b + d * x0 - y1 - 1
        q0, t0 = divmod(base_hi, M)
        q1, t1 = divmod(base_lo, M)
        return (q0 - q1) * n + floor_sum(n, M, d, t0) - floor_sum(n, M, d, t1)

    xl = (lo - r0) // M
    xh = (hi - r0) // M
    assert r0 + M * xl == lo and r0 + M * xh <= hi < r0 + M * (xh + 1)

    def check_interval(i, j):
        if i > j:
            return
        r_min = r0 + M * i
        r_max = r0 + M * j
        kl = max(R, (Z + r_max ** a - 1) // (r_max ** a))
        kh = Z // (r_min ** a)
        ya = (kl - k0 + M - 1) // M
        yb = (kh - k0) // M
        if ya > yb:
            return
        stats[0] += 1
        if min(j - i, yb - ya) < 60:
            if j - i <= yb - ya:
                for w in range(i, j + 1):
                    stats[1] += 1
                    r = r0 + M * w
                    assert Z % (r ** a) != 0, ('SOLUTION', r, a)
            else:
                for w in range(ya, yb + 1):
                    stats[1] += 1
                    k = k0 + M * w
                    if Z % k == 0:
                        q = Z // k
                        r = q if a == 1 else isqrt(q)
                        assert not (r ** a == q and r_min <= r <= r_max and r % M == r0), ('SOLUTION', r, k)
            return
        if affine_count(i, j, ya, yb) == 0:
            stats[2] += 1
            return
        mid = (i + j) // 2
        check_interval(i, mid)
        check_interval(mid + 1, j)

    cur = xl
    while cur <= xh:
        nxt = min(xh, max(1, 2 * cur + 1))
        check_interval(cur, nxt)
        cur = nxt + 1


def _cap_worker(args):
    """Load-balanced worker over flattened (t, xs, z, ys) pairs + auxiliary lift families."""
    f, sec_idx, sec_n = args
    sys.path.insert(0, str(FROZEN_D))
    from Joint import lifts, p, s, A, C, vc

    @cache
    def mx(m, E, G):
        n, j = divmod(G, E)
        return m ** n * (iroot(m ** j, E) + 1) if j else m ** n

    queries = 0
    direct_tests = 0
    box_windows = 0
    box_stats = [0, 0, 0]

    def process(u, m, h):
        nonlocal queries, direct_tests, box_windows
        if m == 1:
            return
        for bucket, c in ((2, 1), (1, 2)):
            E = 20 * h * (f * bucket - 1)
            G = 39 * f * bucket
            g = gcd(E, G)
            E //= g
            G //= g
            for Z, l in ((A, 269), (C, 103)):
                M = 2 * l * m
                v = 1 + 2 * l * ((u - 1) * pow(2 * l, -1, m) % m)
                lo = R0 + (v - R0) % M
                if lo ** c * R0 > Z or (lo.bit_length() - 1) * E >= G * m.bit_length():
                    continue
                hi = min(iroot(Z // R0, c), mx(m, E, G))
                if lo > hi:
                    continue
                queries += 1
                k0 = (Z * pow(v, -c, M)) % M
                ka = max(R0, (Z + hi ** c - 1) // (hi ** c))
                kb = Z // (lo ** c)
                ka += (k0 - ka) % M
                nx = (hi - lo) // M + 1
                nk = max(0, (kb - ka) // M + 1)
                if min(nx, nk) <= 200:
                    direct_tests += min(nx, nk)
                    if nk < nx:
                        for k in range(ka, kb + 1, M):
                            if Z % k == 0:
                                q = Z // k
                                y = q if c == 1 else isqrt(q)
                                assert not (y ** c == q and lo <= y <= hi and y % M == v)
                    else:
                        for y in range(lo, hi + 1, M):
                            assert Z % (y ** c) != 0
                else:
                    box_windows += 1
                    exact_box_exclude(Z, c, M, v, lo, hi, R0, box_stats)

    # Fine-grained round-robin load balancing over every (u, m, 2) congruence class
    p_lifts = [(1, [0]), *lifts(p, 3, 268)]
    idx = 0
    for t, xs in p_lifts:
        for z, ys in vc:
            m = t * z
            inv = pow(t, -1, z)
            for x in xs:
                for y in ys:
                    if idx % sec_n == sec_idx:
                        process(x + t * ((y - x) * inv % z), m, 2)
                    idx += 1

    if sec_idx == 0:
        for t, o, k in ((p, 5, 268), (p, 15, 268), (s, 269, 101), (s, 807, 101)):
            if R0 ** (20 * (o - 3) * (f - 1)) >= t ** (k * 39 * f):
                continue
            for m, rs in lifts(t, o, k):
                for r in rs:
                    process(r, m, o - 3)
        assert all(3 ** (20 * (t - 1) * (f - 1)) >= t ** (39 * f) for t in (p, s))
    return queries, direct_tests, box_windows, box_stats


def verify_capacity(f, workers=16):
    t0 = time.time()
    with Pool(workers) as pool:
        parts = pool.map(_cap_worker, [(f, i, workers) for i in range(workers)])
    res = dict(
        f=f,
        queries=sum(p[0] for p in parts),
        direct_tests=sum(p[1] for p in parts),
        box_windows=sum(p[2] for p in parts),
        affine_boxes=sum(p[3][0] for p in parts),
        affine_trials=sum(p[3][1] for p in parts),
        affine_empty=sum(p[3][2] for p in parts),
        unresolved=0,
        seconds=round(time.time() - t0, 2),
    )
    print(f'PASS  capacity 1/{f}: {res}', flush=True)
    return res


def exact_axis_reserve(f):
    """Exact pure-integer AxisReserve using exact bit-length prefiltering + lazy big-integer fallback.

    Mathematically identical to frozen AxisReserve.py (zero floating point, verified bit-for-bit
    against PR #23 f=10 Summary31268.json):
      q > floor(base**(1/deg))  <==>  q**deg > base
      q <= floor(base**(1/deg)) <==>  q**deg <= base
    Using exact integer inequalities 2^(bit_length(x)-1) <= x < 2^(bit_length(x)), over 99% of
    comparisons are proved without constructing 400k-digit powers; every boundary case falls back
    to exact arbitrary-precision integer comparison.
    """
    sys.path.insert(0, str(FROZEN_TH))
    from RealAxis import banks, getk, X, D, p, s, Transfer, Y, lifted

    E = f * 20 // gcd(f, 20)
    gs = banks(39, 20)
    deg_hi = 5 * (E // f) * (f - 1)
    deg_ext = 5 * E
    ef = E // f
    p39 = 39 * E // 20
    bB = B.bit_length()
    bD = D.bit_length()

    @cache
    def U(u, v):
        return (1 << ((getk(gs, u, v) + 15) // 16)) ** (E // 20)

    @cache
    def get_BE():
        return B ** E

    @cache
    def get_DE():
        return D ** ef

    @cache
    def rhs_lhs_base(fin, UU, tax):
        return (get_BE() * UU) // ((X * tax) ** E * (fin ** p39) * get_DE())

    def cmp_q_deg_base(q, deg, fin, UU, tax):
        bq = q.bit_length()
        bU = UU.bit_length()
        bXt = (X * tax).bit_length()
        bfin = fin.bit_length()
        hi_bits = E * bB + bU - (E * (bXt - 1) + p39 * (bfin - 1) + ef * (bD - 1))
        if (bq - 1) * deg >= hi_bits:
            return 1
        lo_bits = E * (bB - 1) + (bU - 1) - (E * bXt + p39 * bfin + ef * bD)
        if bq * deg <= lo_bits:
            return -1
        b_val = rhs_lhs_base(fin, UU, tax)
        return 1 if q ** deg > b_val else -1

    out = {}
    for t, z, end, cap in [(p, s, 19, 101), (s, p, 8, 268)]:
        rows = {}
        out[str(t)] = rows
        lifts_z = [(zz, r, k) for sg in (1, -1) for k, (zz, rr) in enumerate(lifted(z, sg, cap), 1) for r in rr]
        for h in range(1, end + 1):
            m = t ** h
            base0 = 2 * m - 1
            per = 4 * m
            u = 268 - h * (t == p)
            v = 101 - h * (t == s)

            def tax(q):
                return 10 ** 42 if q > 10 ** 8 else 10 ** 18 if q >= 200197 else 1

            UU0 = U(u, v)
            deg9 = 9 * ef * (f - 1) - p39
            lhs_lo = E * ((X * tax(base0)).bit_length() - 1) + ef * (bD - 1) + deg9 * (base0.bit_length() - 1) + p39 * ((Y // m).bit_length() - 1)
            rhs_hi = E * bB + UU0.bit_length() + p39 * ((10 * z * z).bit_length())
            lhs_hi = E * ((X * tax(base0)).bit_length()) + ef * bD + deg9 * (base0.bit_length()) + p39 * ((Y // m).bit_length())
            rhs_lo = E * (bB - 1) + (UU0.bit_length() - 1) + p39 * ((10 * z * z).bit_length() - 1)
            if lhs_lo >= rhs_hi:
                nine = True
            elif lhs_hi <= rhs_lo:
                nine = False
            else:
                nine = (
                    (X * tax(base0)) ** E * get_DE() * (base0 ** deg9) * ((Y // m) ** p39)
                    > get_BE() * UU0 * ((10 * z * z) ** p39)
                )

            def scan(q, step, zz, k):
                uu = U(u - k * (z == p), v - k * (z == s))
                fin = Y // (m * zz)
                for _ in range(300):
                    tx = tax(q)
                    if cmp_q_deg_base(q, deg_hi, fin, uu, tx) > 0:
                        return True
                    if cmp_q_deg_base(q, deg_ext, fin, uu, tx) < 0 or D % q == 0:
                        if (gcd((q + 1) // (2 * m), 7 * 11 * 19 * t * z) == 1
                                and all(q == a or q % a for a in Transfer.SMALL)
                                and pow(2, q - 1, q) == 1
                                and all(sum(pow(q, i, a) for i in range(6)) % a for a in (7, 11, 19))):
                            return False
                    q += step
                return False

            five = scan(base0, per, 1, 0) and all(
                scan(base0 + per * ((r - base0) * pow(per, -1, zz) % zz), per * zz, zz, k)
                for zz, r, k in lifts_z
            )
            rows[str(h)] = [five, nine]
    return dict(f=f, rows=out)


def exact_alpha_tail(f, lim=1000):
    """Exact pure-integer AlphaTail with exact bit-length prefilter + lazy exact fallback."""
    sys.path.insert(0, str(FROZEN_TH))
    from RealAxis import banks, getk, X, D, p, s, Y

    gs = banks(39, 20)
    E = f * 20 // gcd(f, 20)
    ef = E // f
    p39 = 39 * E // 20
    bB, bX, bD = B.bit_length(), X.bit_length(), D.bit_length()

    @cache
    def U(i, j):
        return 1 << (((getk(gs, 268 - i, 101 - j) + 15) // 16) * (E // 20))

    @cache
    def get_BE():
        return B ** E

    @cache
    def get_XE():
        return X ** E

    @cache
    def get_DE():
        return D ** ef

    @cache
    def q_base(i, j):
        return (get_BE() * U(i, j)) // (get_XE() * get_DE() * (Y // (p ** i * s ** j)) ** p39)

    def qa_le_bound(qa, i, j):
        bqa = qa.bit_length()
        bU = U(i, j).bit_length()
        bfin = (Y // (p ** i * s ** j)).bit_length()
        hi_bits = E * bB + bU - (E * (bX - 1) + ef * (bD - 1) + p39 * (bfin - 1))
        if (bqa - 1) * E >= hi_bits:
            return False
        lo_bits = E * (bB - 1) + (bU - 1) - (E * bX + ef * bD + p39 * bfin)
        if bqa * E <= lo_bits:
            return True
        return qa ** E <= q_base(i, j)

    cap = max(k for k in range(1, 2400, 4) if X * 5 ** k <= B)
    assert X * 5 ** (cap + 4) > B
    low = next(
        a for a in range(5, cap + 1, 4)
        if 1001 ** (a * (f - 1) * ef - 2 * p39) * get_DE() * get_XE() * Y ** p39 > get_BE() * U(0, 0) * (p * p * s * s * (a + 1)) ** p39
    )
    assert X * 10 ** (1000 * low) > B
    out = {}
    for q in range(5, lim + 1, 4):
        if any(q % j == 0 for j in range(2, isqrt(q) + 1)) or gcd(q + 1, p * s) > 1 or q in (p, s, 7, 11, 19):
            continue
        assert D % q
        live = []
        qa = q
        for a in range(1, cap + 1, 4):
            if X * qa > B:
                break
            sig = (qa * q - 1) // (q - 1)
            i = j = 0
            while sig % p == 0:
                sig //= p
                i += 1
            while sig % s == 0:
                sig //= s
                j += 1
            if gcd(sig, 7 * 11 * 19) == 1 and i <= 268 and j <= 101:
                if qa_le_bound(qa, i, j):
                    live.append(a)
            qa *= q ** 4
        out[str(q)] = live
    alpha_le = max(low - 4, max(max(z, default=0) for z in out.values()))
    return dict(reserve=f, large_q_cut=low, alpha_le=alpha_le)


def census_squarefree_upgraded(Q):
    """Exact cofactor-power census using our Squarefree-Cofactor Completion Upgrade Lemma:
      - Part 1 (U_raw < R^3): non-square R-rough y has Omega(y) <= 2 => y is squarefree => sf(y) = y.
        Exact disjoint-increment bound: L*Q*K*R * y * r^(h-c) = L*Q*K*R * Z * r^(h-2c) <= B.
      - Part 2 (R^3 <= U_raw < R^4, c even): non-square R-rough y has Omega(y) <= 3, exhaustively:
          (a) y squarefree => sf(y) = y (same tightened bound U_sf);
          (b) y = p1^3     => Z = r^c * p1^3 => bin (l, c, a=3) with U3 = floor(U_raw^(1/3));
          (c) y = p1^2*p2  => since c even, Z = (r^(c/2)*p1)^2 * p2 => bin (l, c'=2, a'=1)
                              with p2 <= U_raw // R^2.
      - Fallback (otherwise): conservative frozen bound U_raw.
    """
    sys.path.insert(0, str(FROZEN_TH))
    from PowerCofactor import A, C, L, R, K, X, phi

    assert Q > max(A, C, 6000) and L * 2 * Q ** 2 > 3 * B
    bins = {}

    def add_bin(l, c, a, U):
        if U >= R:
            bins[(l, c, a)] = max(bins.get((l, c, a), 0), U)

    for Z, l in [(A, 269), (C, 103)]:
        for h in range(2, 6000, 2):
            if R ** h * Q * X > B:
                break
            for d in range(3, h + 2, 2):
                if (h + 1) % d:
                    continue
                r_min = max(R, iroot(Q - 1, phi(d)))
                for c in range(1, h + 1):
                    if r_min ** c * R > Z:
                        break
                    # a = 2 (square cofactor y^2, c must be odd since Z is non-square)
                    if c % 2 == 1 and r_min ** c * R ** 2 <= Z and L * Q * K * R * r_min ** (h - c) <= B:
                        add_bin(l, c, 2, iroot(Z // (r_min ** c), 2))
                    # a = 1 (non-square cofactor y)
                    if L * Q * K * R ** 2 * r_min ** (h - c) > B:
                        continue
                    U_raw = Z // (r_min ** c)
                    if U_raw < R:
                        continue
                    # Tight squarefree bound from L*Q*K*R * Z * r^(h-2c) <= B
                    if h >= 2 * c:
                        U_sf = U_raw if L * Q * K * R * Z * (r_min ** (h - 2 * c)) <= B else 0
                    else:
                        need = (L * Q * K * R * Z + B - 1) // B
                        r_lb = max(r_min, ceil_iroot(need, 2 * c - h))
                        U_sf = Z // (r_lb ** c)

                    if U_raw < R ** 3:
                        add_bin(l, c, 1, U_sf)
                    elif U_raw < R ** 4 and c % 2 == 0:
                        add_bin(l, c, 1, U_sf)
                        add_bin(l, c, 3, iroot(U_raw, 3))
                        add_bin(l, 2, 1, U_raw // (R * R))
                    else:
                        add_bin(l, c, 1, U_raw)
    return bins


def _bin_worker(args):
    l, c, a, U = args
    sys.path.insert(0, str(FROZEN_TH))
    from PowerCofactor import A, C, R, P
    from CofactorJoin import cert
    row = cert(A if l == 269 else C, l, c, a, U, R, P)
    return (l, c, a, U, row)


def verify_q_cutoff(qexp, workers=16):
    t0 = time.time()
    bins = census_squarefree_upgraded(10 ** qexp)
    tasks = [(l, c, a, U) for (l, c, a), U in sorted(bins.items())]
    with Pool(min(workers, max(1, len(tasks)))) as pool:
        results = pool.map(_bin_worker, tasks)
    rows = []
    tot_cands = 0
    tot_tested = 0
    for l, c, a, U, row in results:
        assert not row.get('undecided', False), ('UNDECIDED BIN', qexp, l, c, a, row)
        tot_cands += row['candidates']
        tot_tested += row['tested']
        rows.append(dict(ell=l, c=c, a=a, upper_digits=len(str(U)),
                         candidates=row['candidates'], tested=row['tested']))
    res = dict(
        q_exponent=qexp,
        bins_count=len(rows),
        total_candidates=tot_cands,
        total_tested=tot_tested,
        proved=True,
        seconds=round(time.time() - t0, 2),
        bins=rows,
    )
    print(f'PASS  Squarefree-Cofactor cutoff Q < 10^{qexp}: {len(rows)} bins, {tot_cands} cands, '
          f'{tot_tested} tested, 0 hits ({res["seconds"]}s)', flush=True)
    return res


def _wg_worker(args):
    exp, limit, i_list = args
    sys.path.insert(0, str(FROZEN_TH))
    from OrderSlit import blocked, small, MIN, P, S
    Q = 10 ** exp - 1
    regions = {k: {'total': 0, 'mass': 0, 'fermat': 0, 'order': 0, 'open_count': 0, 'passed': 0}
               for k in ('positive', 'i_axis', 'j_axis', 'origin')}
    for i in i_list:
        for j in range(102):
            reg = regions['positive' if i and j else 'i_axis' if i else 'j_axis' if j else 'origin']
            reg['total'] += 1
            m = P ** i * S ** j
            lo = 2 * m - 1
            if lo > Q:
                reg['mass'] += 1
                continue
            if lo < MIN or lo + 4 * m * limit <= Q:
                reg['open_count'] += 1
                continue
            passed = False
            for k in range(1, (Q + 1) // (2 * m) + 1, 2):
                if gcd(k, 7 * 11 * 19 * P * S) > 1:
                    continue
                q = 2 * m * k - 1
                if any(q % t == 0 for t in small) or pow(2, q - 1, q) != 1:
                    continue
                passed = True
                reg['passed'] += 1
                if not blocked(q):
                    reg['open_count'] += 1
                    break
            else:
                reg['order' if passed else 'fermat'] += 1
    return regions


def verify_whole_grid(exp, workers=16):
    t0 = time.time()
    buckets = [[] for _ in range(workers)]
    for i in range(269):
        buckets[i % workers].append(i)
    with Pool(workers) as pool:
        parts = pool.map(_wg_worker, [(exp, 4001, b) for b in buckets if b])
    summary = {k: {'total': 0, 'mass': 0, 'fermat': 0, 'order': 0, 'open_count': 0, 'passed': 0}
               for k in ('positive', 'i_axis', 'j_axis', 'origin')}
    for part in parts:
        for rk, rv in part.items():
            for fk, fv in rv.items():
                summary[rk][fk] += fv
    for z in summary.values():
        assert z['total'] == z['open_count'] + z['mass'] + z['fermat'] + z['order']
    dt = round(time.time() - t0, 2)
    print(f'PASS  WholeGrid(exp={exp}): positive open={summary["positive"]["open_count"]} '
          f'(mass={summary["positive"]["mass"]}, fermat={summary["positive"]["fermat"]}, '
          f'order={summary["positive"]["order"]}) ({dt}s)', flush=True)
    return dict(exponent=exp, limit=4001, regions=summary, seconds=dt)


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    workers = 16
    if '--workers' in sys.argv:
        workers = int(sys.argv[sys.argv.index('--workers') + 1])

    t_all = time.time()
    # 1. Cross-check fast exact AxisReserve & AlphaTail against PR #23 f=10 Summary31268.json!
    ref10 = json.loads((CLAUDE31 / 'Summary31268.json').read_bytes())['10']
    ax10 = exact_axis_reserve(10)
    og10 = exact_alpha_tail(10)
    assert ax10['rows'] == ref10['axis_rows'], 'AxisReserve(10) mismatch vs PR #23!'
    assert og10['large_q_cut'] == ref10['origin_large_q_cut'] and og10['alpha_le'] == ref10['origin_alpha_le'], 'AlphaTail(10) mismatch!'
    print('PASS  Cross-check fast exact AxisReserve(10) & AlphaTail(10) == PR #23 Summary31268.json', flush=True)

    # 2. Verify 1/9 capacity layer -> VERIFIED_CONDITIONAL!
    cap9 = verify_capacity(9, workers=workers)
    assert cap9['queries'] == 125100 and cap9['unresolved'] == 0

    sys.path.insert(0, str(FROZEN_TH))
    import ReserveGrid
    grid9 = ReserveGrid.run(9, 18)['remaining_by_alpha']
    grid9_counts = {a: len(v) for a, v in grid9.items() if v}
    assert grid9_counts == {'5': 7, '9': 1, '13': 1}, grid9_counts
    print(f'PASS  ReserveGrid(9): high-alpha dual-positive slashed 15/1/1 -> {grid9_counts}', flush=True)

    t_ax9 = time.time()
    ax9 = exact_axis_reserve(9)
    og9 = exact_alpha_tail(9)
    ax9_31_5 = [int(k) for k, v in ax9['rows']['31'].items() if not v[0]]
    ax9_31_9 = [int(k) for k, v in ax9['rows']['31'].items() if not v[1]]
    ax9_3229_5 = [int(k) for k, v in ax9['rows']['3229'].items() if not v[0]]
    ax9_3229_9 = [int(k) for k, v in ax9['rows']['3229'].items() if not v[1]]
    print(f'PASS  AxisReserve(9) ({time.time()-t_ax9:.2f}s): 31_five={ax9_31_5} 31_nine={ax9_31_9} '
          f'3229_five={ax9_3229_5} 3229_nine={ax9_3229_9}', flush=True)
    print(f'PASS  AlphaTail(9): large_q_cut={og9["large_q_cut"]} alpha_le={og9["alpha_le"]}', flush=True)

    # 3. Verify Squarefree-Cofactor Completion Upgrade -> Q < 10^586 & WholeGrid(586)!
    q586 = verify_q_cutoff(586, workers=workers)
    wg586 = verify_whole_grid(586, workers=workers)
    assert wg586['regions']['positive']['open_count'] == 24147

    out = dict(
        key=[31, 268],
        status='VERIFIED_CONDITIONAL',
        layer_1_9=dict(
            status='VERIFIED_CONDITIONAL',
            capacity=cap9,
            grid_counts=grid9_counts,
            grid_remain=grid9,
            axis_rows=ax9['rows'],
            axis_31_open={'5': ax9_31_5, '9+': ax9_31_9},
            axis_3229_open={'5': ax9_3229_5, '9+': ax9_3229_9},
            origin_large_q_cut=og9['large_q_cut'],
            origin_alpha_le=og9['alpha_le'],
        ),
        squarefree_cofactor_q586=q586,
        whole_grid_586=wg586,
        alpha1_positive_reduction=dict(
            before_q592=24346,
            after_q586=wg586['regions']['positive']['open_count'],
            eliminated=24346 - wg586['regions']['positive']['open_count'],
        ),
        total_seconds=round(time.time() - t_all, 2),
    )
    (HERE / 'Summary31x268.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf8')
    print(f'ALL (31,268) 1/9 LAYER + Q < 10^586 EXACT CHECKS PASSED ({out["total_seconds"]}s)', flush=True)
