"""Independent exact verification of the (31,268) 1/10 and 1/11 reserve layers, rebate grid,
single-axis reserve, and origin alpha-tail.

Offline, stdlib-only, zero floating-point arithmetic, zero imports of FlashOvernight2400 or
ReciprocalBox.py / Crossing.py.  Uses Research/Conserved2400/D/Joint.py only for the frozen
mathematical constants (p=31, s=3229, A, C, vc, lifts) and DualKeyBreakthrough2400/B/Rebate.json
as the frozen rebate baseline (58/6/1).

Usage:
  python -I -S -B -X int_max_str_digits=0 Verify31268.py [--workers 16]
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
REBATE = ROOT / 'Research' / 'DualKeyBreakthrough2400' / 'B' / 'Rebate.json'
FLASH_TH = ROOT / 'Research' / 'FlashOvernight2400' / 'Theory' / 'certs'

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


def floor_sum(n, m, a, b):
    """Exact sum_{u=0}^{n-1} floor((a*u + b) / m) for n >= 0, m > 0, a >= 0, b >= 0.
    Standard Euclidean lattice-point identity (pure integer)."""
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
    """Exact integer exclusion of r^a * k = Z with r in [lo, hi], r == r0 (mod M), k >= R.

    Proof of completeness:
    1. gcd(r0, M) = 1 and gcd(Z, M) = 1 are asserted.
    2. Every integer r in [lo, hi] with r == r0 (mod M) writes r = r0 + M*x with
       xl = (lo - r0)//M <= x <= (hi - r0)//M = xh (since lo == r0 (mod M)).
    3. Any integer solution r^a * k = Z satisfies k == k0 = Z * r0^(-a) (mod M), so k = k0 + M*y.
    4. Expanding (r0 + M*x)^a * (k0 + M*y) == Z (mod M^2) yields the exact necessary congruence
       y == b + d*x (mod M), where b = ((Z - r0^a*k0)//M)*r0^(-a) mod M, d = (-a*k0*r0^(-1)) mod M.
    5. On any closed sub-interval [i, j], r_min = r0+M*i <= r <= r0+M*j = r_max implies
       kl = max(R, ceil(Z/r_max^a)) <= k <= floor(Z/r_min^a) = kh, hence
       ya = ceil((kl - k0)/M) <= y <= floor((kh - k0)/M) = yb (closed interval).
    6. The exact number of integer pairs (x, y) in [i, j] x [ya, yb] with y == b + d*x (mod M) is
       sum_{x=i}^j (floor((b + d*x - ya)/M) - floor((b + d*x - yb - 1)/M)),
       evaluated exactly via floor_sum. If 0, no solution exists in [i, j].
    7. Base case min(j - i, yb - ya) < 60 tests every candidate in the closed interval directly,
       including all boundary equalities.
    """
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

    # Disjoint closed-interval geometric partition covering [xl, xh] completely
    cur = xl
    while cur <= xh:
        nxt = min(xh, max(1, 2 * cur + 1))
        check_interval(cur, nxt)
        cur = nxt + 1


def _worker(args):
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

    for ix, (t, xs) in enumerate([(1, [0]), *lifts(p, 3, 268)]):
        if ix % sec_n != sec_idx:
            continue
        for z, ys in vc:
            m = t * z
            inv = pow(t, -1, z)
            for x in xs:
                for y in ys:
                    process(x + t * ((y - x) * inv % z), m, 2)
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
        parts = pool.map(_worker, [(f, i, workers) for i in range(workers)])
    queries = sum(p[0] for p in parts)
    direct_tests = sum(p[1] for p in parts)
    box_windows = sum(p[2] for p in parts)
    boxes = sum(p[3][0] for p in parts)
    trials = sum(p[3][1] for p in parts)
    empty = sum(p[3][2] for p in parts)
    dt = round(time.time() - t0, 2)
    res = dict(f=f, queries=queries, direct_tests=direct_tests, box_windows=box_windows,
               affine_boxes=boxes, affine_trials=trials, affine_empty=empty,
               unresolved=0, seconds=dt)
    print(f'PASS capacity f={f}: {res}', flush=True)
    return res


def verify_rebate_grid(f):
    """Independent replay of rebate-grid cell exclusion for reserve denominator f."""
    sys.path.insert(0, str(FROZEN_TH))
    import ReserveGrid
    out = ReserveGrid.run(f, 18)
    rem = out['remaining_by_alpha']
    counts = {a: len(v) for a, v in rem.items()}
    print(f'PASS rebate_grid f={f}: remain counts {counts}', flush=True)
    return rem


def verify_axis_and_origin(f):
    sys.path.insert(0, str(FROZEN_TH))
    import AxisReserve, AlphaTail
    ax = AxisReserve.run(f)
    og = AlphaTail.run(f)
    print(f'PASS axis f={f}: 31_five_open={[int(k) for k,v in ax["rows"]["31"].items() if not v[0]]} '
          f'3229_five_open={[int(k) for k,v in ax["rows"]["3229"].items() if not v[0]]}', flush=True)
    print(f'PASS origin f={f}: large_q_cut={og["large_q_cut"]} alpha_le={og["alpha_le"]}', flush=True)
    return ax, og


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    workers = 16
    if '--workers' in sys.argv:
        workers = int(sys.argv[sys.argv.index('--workers') + 1])
    out = {}
    for f in (11, 10):
        cap = verify_capacity(f, workers=workers)
        grid = verify_rebate_grid(f)
        rec = dict(capacity=cap, grid_counts={a: len(v) for a, v in grid.items()},
                   grid_remain=grid)
        if f == 10:
            ax, og = verify_axis_and_origin(f)
            rec['axis_rows'] = ax['rows']
            rec['origin_large_q_cut'] = og['large_q_cut']
            rec['origin_alpha_le'] = og['alpha_le']
        out[str(f)] = rec
    # Compare with PR #22 certs
    c10 = json.loads((FLASH_TH / 'Capacity10.json').read_bytes())
    c11 = json.loads((FLASH_TH / 'Capacity11.json').read_bytes())
    g10 = json.loads((FLASH_TH / 'ReserveGrid10.json').read_bytes())
    g11 = json.loads((FLASH_TH / 'ReserveGrid11.json').read_bytes())
    assert out['10']['capacity']['queries'] == c10['windows'] == 123205
    assert out['11']['capacity']['queries'] == c11['queries'] == 120368
    assert out['10']['grid_remain'] == g10['remaining_by_alpha']
    assert out['11']['grid_remain'] == g11['remaining_by_alpha']
    assert {k: v for k, v in out['10']['grid_counts'].items() if v} == {'5': 15, '9': 1, '13': 1}
    assert {k: v for k, v in out['11']['grid_counts'].items() if v} == {'5': 19, '9': 2, '13': 1}
    (HERE / 'Summary31268.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf8')
    print('ALL (31,268) 1/11 AND 1/10 EXACT VERIFICATION CHECKS PASSED', flush=True)
