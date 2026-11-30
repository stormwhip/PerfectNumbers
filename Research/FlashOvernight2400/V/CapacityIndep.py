"""V independent verification of the (31,268) 1/10 and 1/11 reserve layers.

Two independent parts, both offline and stdlib-only:

PART W -- capacity / reserve windows.
  Rebuilds the exact window list of the frozen joint-cubic reserve model *from the model
  definition* (the frozen Emitter/Joint forcing kernel supplies only the mathematical
  constants A, C, p, s and the cube-root lifting; every window formula, filter, count
  and decision is re-implemented here).  Verified against certs/Capacity10.json and
  certs/Capacity11.json:
    f=10: 123205 windows, 972065 direct integer tests for the short windows;
    f=11: 120368 windows, 118282 exact windows, 2086 deferred windows,
          2476842953 total shorter sides, 2173607469 deferred divisions.
  Then a deterministic sample of at least 30 windows per class is excluded by *direct
  integer enumeration of the shorter side* (no analytic kernel is called).

PART R -- rebate-cell removals (per alpha residual sets 15/1/1 and 19/2/1).
  Replays the frozen 1/f reserve cell criterion with an independent implementation:
  capacity bounds ci/ce recomputed from the exact budget identity, necessary Euler
  conditions (gcd, small-prime, Fermat, cyclotomic sums mod 7/11/19, C-divisibility)
  re-implemented, and the n-scan over odd n and over the n = m^-1 (mod 103) class is
  re-derived.  Compares the surviving cell sets with certs/ReserveGrid10.json and
  certs/ReserveGrid11.json (residuals 15/1/1 and 19/2/1) and with the frozen input
  Research/DualKeyBreakthrough2400/B/Rebate.json (58/6/1).

The frozen files are used for the model's mathematical constants only; the
CANDIDATE analytic tools (Theory/ReciprocalBox.py, Theory/Crossing.py) are NOT used
here and their 1/10-layer role is reported separately (see Verification.md): the
1/10 capacity layer has no independent signature for windows whose shorter side
exceeds the sampled bound, whereas the 1/11 layer is pure exact enumeration.

Usage: python -I -S -B -X int_max_str_digits=0 CapacityIndep.py [--part W|R|all]
                                                              [--samples 30] [--sample-max 3000000]
Exit code nonzero on any mismatch.
"""
import json
import sys
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FLASH = ROOT / 'Research' / 'FlashOvernight2400' / 'Theory' / 'certs'
FROZEN_D = ROOT / 'Research' / 'Conserved2400' / 'D'
FROZEN_TH = ROOT / 'Research' / 'DualKeyBreakthrough2400' / 'Theory'
REBATE = ROOT / 'Research' / 'DualKeyBreakthrough2400' / 'B' / 'Rebate.json'

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('FAIL ' + msg, flush=True)
    return cond


def iroot(n, k):
    """floor(n^(1/k)) exact, pure integer Newton."""
    if n < 2 or k == 1:
        return n
    if k == 2:
        from math import isqrt
        return isqrt(n)
    x = 1 << ((n.bit_length() + k - 1) // k)
    while True:
        y = ((k - 1) * x + n // x ** (k - 1)) // k
        if y >= x:
            return x
        x = y


# =============================================================== PART W
def build_windows(f):
    """Yield (l, c, M, v, lo, hi) for every reserve window of denominator f."""
    sys.path.insert(0, str(FROZEN_D))
    from Joint import lifts, p, s, A, C, vc

    R0 = 10 ** 11 + 1
    zs = {269: A, 103: C}

    def mx(m, E, G):
        # integer upper bound for m^(G/E) (same envelope as the frozen model)
        n, j = divmod(G, E)
        return m ** n * (iroot(m ** j, E) + 1) if j else m ** n

    def emit(u, m, h):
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
                yield (l, c, M, v, lo, hi)

    for (t, xs) in [(1, [0]), *lifts(p, 3, 268)]:
        for (z, ys) in vc:
            m = t * z
            inv = pow(t, -1, z)
            for x in xs:
                for y in ys:
                    yield from emit(x + t * ((y - x) * inv % z), m, 2)
    for t, o, k in ((p, 5, 268), (p, 15, 268), (s, 269, 101), (s, 807, 101)):
        if R0 ** (20 * (o - 3) * (f - 1)) >= t ** (k * 39 * f):
            continue
        for (m, rs) in lifts(t, o, k):
            for r in rs:
                yield from emit(r, m, o - 3)


def window_geometry(l, c, M, v, lo, hi):
    """Return (Z, n, nk, ka, kb, r0, side, count) for one window."""
    sys.path.insert(0, str(FROZEN_D))
    from Joint import A, C
    R0 = 10 ** 11 + 1
    Z = A if l == 269 else C
    n = (hi - lo) // M + 1
    r0 = Z * pow(v, -c, M) % M
    ka = max(R0, (Z + hi ** c - 1) // hi ** c)
    ka += (r0 - ka) % M
    kb = Z // lo ** c
    nk = max(0, (kb - ka) // M + 1)
    if nk < n:
        return Z, n, nk, ka, kb, r0, 'k', nk
    return Z, n, nk, ka, kb, r0, 'y', n


def enumerate_window(l, c, M, v, lo, hi):
    """Exhaustively test the shorter side; True iff no genuine (y,k) with y^c k = Z."""
    Z, n, nk, ka, kb, r0, side, cnt = window_geometry(l, c, M, v, lo, hi)
    if side == 'k':
        for k in range(ka, kb + 1, M):
            if Z % k == 0:
                y = iroot(Z // k, c)
                if y ** c * k == Z and lo <= y <= hi and y % M == v:
                    return False
        return True
    for y in range(lo, hi + 1, M):
        if Z % y ** c == 0:
            return False
    return True


def part_w(samples, sample_max):
    sys.path.insert(0, str(FROZEN_D))
    from Joint import A, C
    print('PART W: independent rebuild of the reserve-window lists', flush=True)
    expected = {
        10: dict(queries=123205, direct=972065, deferred=None),
        11: dict(queries=120368, direct=303235484, deferred=2173607469,
                 completed=118282, deferred_n=2086, total=2476842953),
    }
    for f in (10, 11):
        # single pass: exact counts, sums of shorter sides, and a deterministic
        # spread reservoir of windows for direct enumeration
        queries = 0
        sum_min = 0
        direct_sum = 0
        mid_sum = 0
        short = 0
        deferred_sum = 0
        deferred_n = 0
        analytic_n = 0
        buckets = {'short': 0, 'mid': 0, 'long': 0}
        res = {'short': [], 'mid': [], 'long': []}
        nseen = {'short': 0, 'mid': 0, 'long': 0}
        stride = {'short': 1, 'mid': 1, 'long': 1}
        for (l, c, M, v, lo, hi) in build_windows(f):
            Z, n, nk, ka, kb, r0, side, cnt = window_geometry(l, c, M, v, lo, hi)
            queries += 1
            sum_min += cnt
            if cnt <= 200:
                short += 1
                direct_sum += cnt
                cls = 'short'
            elif cnt <= 300000:
                cls = 'mid'
                mid_sum += cnt
            else:
                cls = 'long'
                deferred_n += 1
                deferred_sum += cnt
            buckets[cls] += 1
            if f == 10 and cnt > 200:
                analytic_n += 1
            # spread reservoir: every stride-th window, halving the list when full
            if nseen[cls] % stride[cls] == 0:
                res[cls].append((l, c, M, v, lo, hi, cnt))
                if len(res[cls]) > 4 * samples:
                    res[cls] = res[cls][::2]
                    stride[cls] *= 2
            nseen[cls] += 1
        e = expected[f]
        check(queries == e['queries'], 'f=%d window count %d == receipt %d'
              % (f, queries, e['queries']))
        if f == 10:
            check(direct_sum == e['direct'], 'f=10 direct integer tests %d == receipt %d'
                  % (direct_sum, e['direct']))
        if f == 11:
            check(direct_sum + mid_sum == e['direct'], 'f=11 completed-window divisions %d == receipt %d'
                  % (direct_sum + mid_sum, e['direct']))
            check(deferred_n == e['deferred_n'], 'f=11 deferred windows %d == receipt %d'
                  % (deferred_n, e['deferred_n']))
            check(deferred_sum == e['deferred'], 'f=11 deferred divisions %d == receipt %d'
                  % (deferred_sum, e['deferred']))
            check(sum_min == e['total'], 'f=11 total shorter sides %d == receipt %d'
                  % (sum_min, e['total']))
            check(queries - deferred_n == e['completed'],
                  'f=11 completed windows %d == receipt %d' % (queries - deferred_n, e['completed']))
        print('  f=%d windows=%d short(<=200)=%d direct_sum=%d mid(200,300k)=%d long(>300k)=%d '
              'sum_min=%d deferred_sum=%d' % (f, queries, buckets['short'], direct_sum,
                                              buckets['mid'], buckets['long'], sum_min, deferred_sum),
              flush=True)

        # direct enumeration of a faithful, spread sample from each class:
        #   short: shorter side <= 200 (all enumerable)
        #   mid:   200 < shorter side <= 300000 (author-enumerated for f=11;
        #          author-analytic for f=10 -- here enumerated directly)
        #   long:  shorter side > 300000 (author-deferred for f=11,
        #          author-analytic for f=10) -- only those <= sample_max are sampled
        test_n = {'short': 0, 'mid': 0, 'long': 0}
        div_n = {'short': 0, 'mid': 0, 'long': 0}
        for cls in ('short', 'mid', 'long'):
            cand = res[cls]
            if cls != 'short':
                cand = [w for w in cand if w[6] <= sample_max]
            if not cand:
                continue
            cand = sorted(cand, key=lambda w: w[6])
            want = min(samples, len(cand))
            sel = []
            for k in range(want):
                idx = k * (len(cand) - 1) // max(1, want - 1) if want > 1 else 0
                sel.append(cand[idx])
            sel = sorted(set(sel), key=lambda w: w[6])
            for (l, c, M, v, lo, hi, cnt) in sel:
                ok = enumerate_window(l, c, M, v, lo, hi)
                check(ok, 'f=%d %s window (l=%d,c=%d,cnt=%d) has no genuine solution'
                      % (f, cls, l, c, cnt))
                test_n[cls] += 1
                div_n[cls] += cnt
        print('  f=%d sampled: short %d (%d div), mid %d (%d div), long %d (%d div)'
              % (f, test_n['short'], div_n['short'], test_n['mid'], div_n['mid'],
                 test_n['long'], div_n['long']), flush=True)
        check(test_n['short'] >= 30, 'f=%d sampled at least 30 short windows' % f)
        check(test_n['mid'] >= 30 or buckets['mid'] < 30,
              'f=%d sampled at least 30 mid windows (have %d)' % (f, test_n['mid']))
    return 0


# =============================================================== PART R
def part_r(samples_unused=0):
    sys.path.insert(0, str(FROZEN_D))
    sys.path.insert(0, str(ROOT / 'Research' / 'DualKeyBreakthrough2400' / 'B'))
    print('PART R: independent replay of the 1/f reserve cell removals', flush=True)
    import Rebate  # frozen model constants only (not the new reserve code)
    p, s = Rebate.p, Rebate.s
    X, D, A, C, B = Rebate.X, Rebate.D, Rebate.A, Rebate.C, Rebate.B
    Y = p ** 268 * s ** 101
    gs = Rebate.improved()
    hist = json.loads(REBATE.read_bytes())['remaining_by_exact_alpha']
    counts = {a: len(v) for a, v in hist.items()}
    check(counts.get('5') == 58 and counts.get('9') == 6 and counts.get('13') == 1,
          'frozen rebate input set has 58/6/1 cells for alpha 5/9/13 (got %r)'
          % {a: counts.get(a) for a in ('5', '9', '13')})

    def getk_cell(u, v):
        total = 0
        for bank in gs:
            for pos in bank.values():
                best = 0
                for (i, j), k in pos.items():
                    if i <= u and j <= v and k > best:
                        best = k
                total += best
        return total

    def cell_live(i, j, alpha, f):
        m = p ** i * s ** j
        E = 20 * f // gcd(20, f)
        U = 1 << ((getk_cell(268 - i, 101 - j) + 15) // 16)
        F = B ** E * U ** (E // 20) // (X ** E * (Y // m) ** (39 * E // 20))
        eff = (f - 1) * alpha * (E // f)

        def cap(q0):
            H0 = 10 ** 42 if q0 > 10 ** 8 else 10 ** 18 if q0 >= 200197 else 1
            T = F // H0 ** E
            return (min(iroot(T // A ** (E // f), alpha * E),
                        iroot(T // D ** (E // f), eff)),
                    iroot(T // D ** (E // f), alpha * E))

        ci0, ce0 = cap(2 * m - 1)
        ci, ce = cap(10 ** 8 + 1)
        small = Rebate.Transfer.SMALL

        def test(n):
            q = 2 * m * n - 1
            inside, outside = (ci, ce) if q > 10 ** 8 else (ci0, ce0)
            if q > inside:
                return 1                      # capacity excludes every larger n
            if q > outside and C % q:
                return 0                      # q cannot be an internal source of C
            if gcd(n, 7 * 11 * 19 * p * s) > 1:
                return 0
            if any(q != t and q % t == 0 for t in small):
                return 0
            if pow(2, q - 1, q) != 1:
                return 0
            if any(sum(pow(q, u, t) for u in range(alpha + 1)) % t == 0 for t in (7, 11, 19)):
                return 0
            return -1                         # survivor under the necessary conditions

        # for n < 10001: every odd n must be excluded
        for n in range(1, 10001, 2):
            st = test(n)
            if st == 1:
                return False
            if st == -1:
                return True
        # for n >= 10001: only n = m^-1 (mod 103) can have q | C; all other n are
        # excluded by capacity once q(10001) is beyond both outside bounds.
        n = 10001
        q = 2 * m * n - 1
        if q <= max(ce, min(10 ** 8, ce0)):
            return True
        n += (pow(m, -1, 103) - n) % 103
        n += 103 * (n % 2 == 0)
        for r in range(n, n + 206 * 10000, 206):
            st = test(r)
            if st == 1:
                return False
            if st == -1:
                return True
        return True

    expected = {
        10: {'5': 15, '9': 1, '13': 1, 'removed': {'5': 43, '9': 5, '13': 0}},
        11: {'5': 19, '9': 2, '13': 1, 'removed': {'5': 39, '9': 4, '13': 0}},
    }
    for f in (10, 11):
        cert = json.loads((FLASH / ('ReserveGrid%d.json' % f)).read_bytes())['remaining_by_alpha']
        live = {}
        removed = {}
        for a in sorted(hist, key=int):
            prev = [tuple(c) for c in hist[a]]
            mine = []
            rem = 0
            for (i, j) in prev:
                if cell_live(i, j, int(a), f):
                    mine.append((i, j))
                else:
                    rem += 1
            live[a] = [list(c) for c in mine]
            removed[a] = rem
        for a in ('5', '9', '13'):
            check(len(live[a]) == expected[f][a],
                  'f=%d alpha=%s residual cell count %d == receipt %d'
                  % (f, a, len(live[a]), expected[f][a]))
            check(removed[a] == expected[f]['removed'][a],
                  'f=%d alpha=%s removed cells %d == receipt %d'
                  % (f, a, removed[a], expected[f]['removed'][a]))
        check({a: live[a] for a in live} == {a: [list(c) for c in cert[a]] for a in cert},
              'f=%d independently replayed residual cell sets equal ReserveGrid%df.json'
              % (f, f))
        print('  f=%d residual sizes %r removed %r' % (f, [len(live[a]) for a in sorted(live, key=int)],
                                                       [removed[a] for a in sorted(removed, key=int)]),
              flush=True)
    return 0


def main():
    assert __debug__, 'run without -O'
    samples = 30
    if '--samples' in sys.argv:
        samples = int(sys.argv[sys.argv.index('--samples') + 1])
    sample_max = 3000000
    if '--sample-max' in sys.argv:
        sample_max = int(sys.argv[sys.argv.index('--sample-max') + 1])
    part = 'all'
    if '--part' in sys.argv:
        part = sys.argv[sys.argv.index('--part') + 1]
    if part in ('W', 'all'):
        part_w(samples, sample_max)
    if part in ('R', 'all'):
        part_r()
    if FAIL:
        print('RESULT: FAIL (%d failed checks); first: %s' % (len(FAIL), FAIL[0]))
        return 1
    print('RESULT: PASS (independent 1/10 and 1/11 reserve-layer checks)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
