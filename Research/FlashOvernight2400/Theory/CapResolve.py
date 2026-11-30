"""Exactly resolve every window deferred by the power-cofactor capacity audit.

Reads certs/Plan<f>.json (produced by CapPlan.py) and finishes, by full integer
enumeration of the shorter side, every window that the frozen audit deferred because
its shorter side exceeded the page cap.  No probable-prime test is used anywhere: every
candidate is settled by exact integer division / exact c-th root extraction.

Usage: python -I -S -B -X int_max_str_digits=0 CapResolve.py <f> [workers] [chunk]
Writes certs/Capacity<f>.json only with --record.
"""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
D = HERE.parents[1] / 'Conserved2400' / 'D'
FROZEN = HERE.parents[1] / 'DualKeyBreakthrough2400' / 'Theory'
sys.path.insert(0, str(D))


def iroot(n, k):
    """floor(n^(1/k)) for n >= 0, k >= 1, pure integer Newton."""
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


def work(args):
    """Verify one chunk of one window; return (divisions, failures, window_tag)."""
    l, c, m, v, lo, hi, side, start, stop = args
    import Joint
    Z = Joint.A if l == 269 else Joint.C
    M = 2 * l * m
    if side == 'y':
        div = 0
        for t in range(start, stop):
            y = lo + t * M
            div += 1
            if Z % y ** c == 0:
                return div, [('y', str(y))], (l, c, str(m), start)
        return div, [], None
    r0 = Z * pow(v, -c, M) % M
    ka = max(10 ** 11 + 1, (Z + hi ** c - 1) // hi ** c)
    ka += (r0 - ka) % M
    div = 0
    for t in range(start, stop):
        k = ka + t * M
        div += 1
        if Z % k == 0:
            y = iroot(Z // k, c)
            if y ** c * k == Z and lo <= y <= hi and y % M == v:
                return div, [('k', str(k), str(y))], (l, c, str(m), start)
    return div, [], None


def plan_chunks(entry, chunk):
    l, c, h, ms, vs, los, his, n, nk = entry
    m, v, lo, hi = int(ms), int(vs), int(los), int(his)
    M = 2 * l * m
    side, cnt = ('k', nk) if nk < n else ('y', n)
    out = []
    t = 0
    while t < cnt:
        out.append((l, c, m, v, lo, hi, side, t, min(cnt, t + chunk)))
        t += chunk
    return side, cnt, out


def main():
    assert __debug__
    f = int(sys.argv[1])
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    chunk = int(sys.argv[3]) if len(sys.argv) > 3 else 200000
    plan = json.loads((HERE / 'certs' / f'Plan{f}.json').read_bytes())
    tasks = []
    sides = {}
    for e in plan['deferred']:
        side, cnt, cs = plan_chunks(e, chunk)
        sides[side] = sides.get(side, 0) + 1
        tasks.extend(cs)
    print('deferred windows', len(plan['deferred']), 'sides', sides, 'tasks', len(tasks), flush=True)
    t0 = time.time()
    div = 0
    fails = []
    done = 0
    with Pool(nw) as pool:
        for d, fl, tag in pool.imap_unordered(work, tasks, chunksize=8):
            div += d
            if fl:
                fails.extend(fl)
            done += 1
            if done % 2000 == 0:
                print('progress', done, '/', len(tasks), 'divisions', div,
                      'seconds', round(time.time() - t0, 1), flush=True)
    cert = dict(f=f, workers=nw, chunk=chunk,
                queries=plan['queries'], completed=plan['completed'],
                tested=plan['tested'] + div,
                deferred=[],
                resolved_windows=len(plan['deferred']),
                resolved_divisions=div,
                resolution_failures=fails)
    print(json.dumps({k: (len(v) if k in ('deferred', 'resolution_failures') else v)
                      for k, v in cert.items()}), 'seconds', round(time.time() - t0, 1), flush=True)
    out = HERE / 'certs' / f'Capacity{f}.json'
    if '--record' in sys.argv:
        assert not fails, 'a real cofactor solution was found: reserve claim fails'
        out.write_text(json.dumps(cert, indent=1) + '\n', encoding='utf8')
        print('recorded', out, flush=True)


if __name__ == '__main__':
    main()
