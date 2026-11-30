"""Offline verifier for Research/FlashOvernight2400/Theory.

Part A -- (31,268) new reserve layers, rebuilt from the frozen forcing kernel:
    f = 10 : 1/10 reserve, dual analytic exclusion pass (reciprocal-box + crossing-line).
    f = 11 : 1/11 reserve, exact integer resolution of every window.
  For every window: shorter side <= 200 is tested by direct exact division; every larger
  window is re-excluded by *both* frozen analytic kernels (ReciprocalBox.box,
  Crossing.cross), which assert if a genuine cofactor solution is found.  Counts are
  compared with the recorded certificates.

Part B -- the 43-key Scan2 certificate: independent reconstruction of A, of all
  cyclotomic residuals (from scratch: strip named primes, quotient must be a perfect
  square, residual must be R-rough by an independent arithmetic-progression trial
  division), of every Euler branch (exact witness plus exhaustive minimality search)
  and of the final lower bound / floor.

Part C -- reserve-grid cell removals (VerifyReserve.run) and axis rows (AxisCheck.main).

Usage: python -I -S -B -X int_max_str_digits=0 VerifyTheory.py [--skip-slow]
Exit code nonzero on any failure.  Expected runtime a few minutes.
"""
import json
import sys
from math import gcd, isqrt, lcm, prod
from pathlib import Path
from functools import cache

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parents[1]
D = FROZEN / 'Conserved2400' / 'D'
TH = FROZEN / 'DualKeyBreakthrough2400' / 'Theory'
B = 10 ** 2400


def iroot(n, k):
    if n < 2 or k == 1:
        return n
    if k == 2:
        return isqrt(n)
    x = 1 << ((n.bit_length() + k - 1) // k)
    while True:
        y = ((k - 1) * x + n // x ** (k - 1)) // k
        if y >= x:
            return x
        x = y


@cache
def phi(p, d):
    x = p ** d - 1
    for k in range(1, d):
        if d % k == 0:
            x //= phi(p, k)
    return x


def first(a, mod, lo):
    return lo + (a - lo) % mod


# ------------------------------------------------------------------ Part A
def build_windows(f):
    sys.path.insert(0, str(D))
    from Joint import lifts, p, s, A, C, vc
    R0 = 10 ** 11 + 1

    def bound(mod, E, G):
        n, j = divmod(G, E)
        return mod ** n * (1 if not j else iroot(mod ** j, E) + 1)

    windows = []

    def test(u, m, h):
        if m == 1:
            return
        for bucket, c in [(2, 1), (1, 2)]:
            E = 20 * h * (f * bucket - 1)
            G = 39 * f * bucket
            g = gcd(E, G)
            E //= g
            G //= g
            for Z, l in [(A, 269), (C, 103)]:
                M = 2 * l * m
                v = 1 + 2 * l * ((u - 1) * pow(2 * l, -1, m) % m)
                lo = R0 + (v - R0) % M
                if lo ** c * R0 > Z or (lo.bit_length() - 1) * E >= G * m.bit_length():
                    continue
                hi = min(iroot(Z // R0, c), bound(m, E, G))
                if lo > hi:
                    continue
                windows.append((l, c, M, v, lo, hi))

    for (t, xs) in [(1, [0]), *lifts(p, 3, 268)]:
        for z, ys in vc:
            m = t * z
            inv = pow(t, -1, z)
            for x in xs:
                for y in ys:
                    test(x + t * ((y - x) * inv % z), m, 2)
    for t, o, k in [(p, 5, 268), (p, 15, 268), (s, 269, 101), (s, 807, 101)]:
        if R0 ** (20 * (o - 3) * (f - 1)) >= t ** (k * 39 * f):
            continue
        for m, rs in lifts(t, o, k):
            for r in rs:
                test(r, m, o - 3)
    return windows


def _part_a_worker(args):
    f, start, stop = args
    sys.path.insert(0, str(D))
    from Joint import A, C
    sys.path.insert(0, str(TH))
    from ReciprocalBox import box
    from Crossing import cross
    R0 = 10 ** 11 + 1
    windows = build_windows(f)
    Zs = {269: A, 103: C}
    direct = 0
    boxes = [0, 0, 0]
    forms = [0, 0, 0]
    total_min_side = 0
    for l, c, M, v, lo, hi in windows[start:stop]:
        Z = Zs[l]
        r0 = Z * pow(v, -c, M) % M
        ka = max(R0, (Z + hi ** c - 1) // hi ** c)
        ka += (r0 - ka) % M
        kb = Z // lo ** c
        n = (hi - lo) // M + 1
        nk = max(0, (kb - ka) // M + 1)
        total_min_side += min(n, nk)
        if min(n, nk) <= 200:
            if nk < n:
                for kk in range(ka, kb + 1, M):
                    if Z % kk == 0:
                        y = iroot(Z // kk, c)
                        assert not (y ** c * kk == Z and lo <= y <= hi and y % M == v)
                    direct += 1
            else:
                for y in range(lo, hi + 1, M):
                    assert Z % y ** c
                    direct += 1
        else:
            st = [0, 0, 0]
            box(Z, c, M, v, lo, hi, R0, st)
            for i in range(3):
                boxes[i] += st[i]
            st2 = [0, 0, 0]
            cross(Z, c, M, v, lo, hi, R0, st2)
            for i in range(3):
                forms[i] += st2[i]
    return len(windows), direct, boxes, forms, total_min_side


def verify_reserve_layer(f, cert):
    from multiprocessing import Pool
    windows = build_windows(f)
    assert len(windows) == cert.get('windows', cert.get('queries')), \
        (f, 'window count', len(windows), cert.get('windows', cert.get('queries')))
    n = 16
    cuts = [(i * len(windows) // n, (i + 1) * len(windows) // n) for i in range(n)]
    with Pool(n) as pool:
        parts = pool.map(_part_a_worker, [(f, a, b) for a, b in cuts])
    assert all(p[0] == len(windows) for p in parts), 'window rebuild mismatch'
    direct = sum(p[1] for p in parts)
    boxes = [sum(p[2][i] for p in parts) for i in range(3)]
    forms = [sum(p[3][i] for p in parts) for i in range(3)]
    total_min_side = sum(p[4] for p in parts)
    if 'analytic_passes' in cert:
        assert direct == cert['direct_integer_tests'], (f, 'direct', direct)
        ap = cert['analytic_passes']
        assert boxes[0] == ap['reciprocal_box']['affine_boxes'], ('boxes', boxes, ap)
        assert boxes[1] == ap['reciprocal_box']['direct_trials_inside_boxes']
        assert boxes[2] == ap['reciprocal_box']['empty_boxes']
        assert forms[0] == ap['crossing_line']['empty_boxes']
        assert forms[1] == ap['crossing_line']['linear_forms']
    else:
        assert cert['deferred'] == [] and cert['resolution_failures'] == []
        assert total_min_side == cert['tested'], (f, 'exact total', total_min_side, cert['tested'])
    print(f'part A: f={f} windows={len(windows)} direct={direct} boxes={boxes} '
          f'forms={forms[:2]} OK', flush=True)
    return len(windows)


# ------------------------------------------------------------------ Part B
def isprime_small(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def no_candidate_below(b, d, p, e, cap):
    """Exhaustive single-direction search: return a witness (s, m, q) with m < cap
    satisfying all necessary Euler conditions, or None."""
    t = 1
    for s_ in range(e + 1):
        if 2 * t - 1 > b:
            break
        if gcd(t, d) == 1:
            u = pow(t, -1, d)
            u += d * (u % 2 == 0)
            lo = max(1, (10 ** 5 + 2 + 2 * t - 1) // (2 * t))
            hi = min(cap - 1, (b + 1) // (2 * t))
            st = lo + ((u - lo) % (2 * d))
            for m in range(st, hi + 1, 2 * d):
                q = 2 * t * m - 1
                if b % q == 0:
                    return (s_, m, q)
        t *= p
    return None


def check_key(args):
    p, e, row = args
    R = row['R']
    M = row['M']
    A = (p ** (e + 1) - 1) // (p - 1)
    named = [int(r) for r in row['named']]
    namedprod = 1
    for r in named:
        assert isprime_small(r), ('named not prime', p, e, r)
        t, c = A, 0
        while t % r == 0:
            t //= r
            c += 1
        assert c % 2 == 1, ('named multiplicity', p, e, r)
        namedprod *= r
    blocks = [(int(d), int(x), int(c), int(ex), int(a3)) for d, x, c, ex, a3 in row['blocks']]
    assert len({b[0] for b in blocks}) == len(blocks)
    for i in range(len(blocks)):
        for j in range(i):
            assert gcd(blocks[i][1], blocks[j][1]) == 1, ('coprime blocks', p, e)
    for d, x, c, ex, a3 in blocks:
        assert (e + 1) % d == 0
        fx = phi(p, d)
        q = fx
        for r in named:
            while q % r == 0:
                q //= r
        assert q % x == 0, ('x divides stripped block', p, e, d)
        qq = q // x
        s2 = isqrt(qq)
        assert s2 * s2 == qq, ('strip quotient square', p, e, d)
        assert isqrt(x) ** 2 != x, ('residual nonsquare', p, e, d)
        step = 2 * d
        if ex:
            assert c == x and x < R ** 3, ('exact residual', p, e, d)
        else:
            assert c >= R + 1 and c % step == 1, ('bound congruence', p, e, d)
            if x % 4 == 3:
                assert c % 4 == 3, ('3 mod 4 bound', p, e, d)
        assert a3 >= R + 1 and a3 % step == 1 and a3 % 4 == 3
        lim = min(R, isqrt(x))
        if x <= R:
            assert not isprime_small(x), ('prime residual <= R', p, e, d)
        q0 = first(1, step, 10 ** 5 + 1)
        while q0 <= lim:
            assert x % q0, ('residual not R-rough', p, e, d, q0)
            q0 += step
    base = namedprod * prod(b[2] for b in blocks)
    opts = [base]
    euler = {(x['kind'], int(x['id'])): x for x in row['euler']}
    for r in named:
        if r % 4 == 1:
            m = (r + 1) // 2
            while m % p == 0:
                m //= p
            opts.append(max(base // r, lcm(namedprod // r, m)))
            ent = euler[('named', r)]
            assert int(ent['m']) == m and ent['found'] and int(ent['price']) == opts[-1]
    for d, x, c, ex, a3 in blocks:
        if x % 4 == 3 and not ex:
            assert ('block', d) not in euler
            continue
        ent = euler[('block', d)]
        m = int(ent['m'])
        if ent['found']:
            s0, wq = int(ent['witness'][0]), int(ent['witness'][1])
            t = p ** s0
            assert 2 * t * m - 1 == wq and wq > 10 ** 5 and wq % (2 * d) == 1
            assert x % wq == 0, ('Euler witness', p, e, d, wq)
            assert no_candidate_below(x, d, p, e, m) is None, ('non-minimal m', p, e, d)
        else:
            assert m == M, ('cap value', p, e, d)
            assert no_candidate_below(x, d, p, e, M) is None, ('missed candidate', p, e, d)
        if ex and x % 4 == 1:
            price = max(base // x, m)
        elif ex and x % 4 == 3:
            price = max((base // x) * a3, m)
        else:
            price = max(base // c, m)
        opts.append(price)
        assert int(ent['price']) == price
    h = min(opts)
    lower = p ** e * A * h
    assert int(row['base']) == base and int(row['h']) == h
    assert int(row['lower']) == lower and row['floor'] == len(str(lower)) - 1
    assert row['closed'] == (lower > B)
    return p, e, row['floor']


def verify_scan2():
    cert = json.loads((HERE / 'certs' / 'Scan2.json').read_bytes())
    frozen = {(r['p'], r['e']): r['new_floor']
              for r in json.loads((TH / 'Scan.json').read_bytes())['rows']}
    results = []
    for row in cert['rows']:
        p, e, floor = check_key((row['p'], row['e'], row))
        fz = frozen.get((p, e))
        assert row['frozen_floor'] == fz
        assert row['gain'] == (None if fz is None else floor - fz)
        results.append((p, e, floor, row['gain']))
    print('part B: 43 keys independently checked; gains', sum(1 for r in results if (r[3] or 0) > 0),
          'max gain', max((r[3] or 0) for r in results),
          'closures', sum(1 for r in results if r[2] >= 2400), flush=True)


# ------------------------------------------------------------------ main
def main():
    assert __debug__
    cap10 = json.loads((HERE / 'certs' / 'Capacity10.json').read_bytes())
    verify_reserve_layer(10, cap10)
    cap11 = json.loads((HERE / 'certs' / 'Capacity11.json').read_bytes())
    verify_reserve_layer(11, cap11)
    verify_scan2()
    if '--skip-slow' not in sys.argv:
        sys.path.insert(0, str(HERE))
        import VerifyReserve
        for f in (10, 11):
            VerifyReserve.run(f)
        import AxisCheck
        sys.argv = ['AxisCheck.py', '10']
        AxisCheck.main()
    print('ALL VERIFICATION CHECKS PASSED')


if __name__ == '__main__':
    main()

