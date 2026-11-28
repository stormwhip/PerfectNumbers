"""Discovery-only targeted hunt: certify prime emissions on many candidates of the
binding nodes, attach them, and re-repair.  Uses the Attach machinery."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from Attach import Attach, ensure_chain, load_gen, save_gen  # noqa: E402
from FastForest import sigma_odd  # noqa: E402
import Grow31  # noqa: E402
import sympy

CERT_CAP = 2 ** 64


def hunt(h, roots, bestf, rounds=30, spread=12, chaincap=10, timelimit=1800):
    load_gen()
    t0 = time.time()
    g = Attach(h, roots, head=256, maxtime=3600, start=str(bestf))
    added_total = 0
    for it in range(rounds):
        v, mark = g.ff.lower()
        if v > g.best_v:
            g.best_v = v
            g.best_own = dict(g.ff.owners)
        print('it', it, 'digits', len(str(v)) - 1, 'own', len(g.ff.owners),
              'chains', g.added_big, 't', round(time.time() - t0, 1), flush=True)
        if v > 10 ** 2400:
            return g
        if time.time() - t0 > timelimit:
            break
        wit = list(g.ff.witness(mark))
        added = 0
        for (z, f, Cv) in reversed(wit):
            if z in g.s.rows or z in g.s.bad:
                continue
            span = g.ff  # FastForest
            # collect candidate exponents near the binding one
            L = [f]
            for k in range(1, spread + 1):
                L.extend((f - 2 * k, f + 2 * k))
            for ff_ in L:
                if ff_ < 0:
                    continue
                if z.bit_length() * (ff_ + 1) > 120000:
                    continue
                S = sigma_odd(z, ff_)
                if S <= 1:
                    continue
                Core = g.ff.entry(z, ff_)[1]
                if Core <= 1 or Core < CERT_CAP or Core.bit_length() > g.MAXBITS:
                    continue
                if g.added_big >= chaincap:
                    break
                b = g.try_attach(g.ff, z, ff_, Core)
                added += b
                # bank-listed factors are prime divisors even when the stripped
                # residual is composite; certify those that are attachable
                if g.added_big < chaincap and Grow31.BANK is not None:
                    for x in Grow31.BANK.query(f'{z} {ff_ + 1}'):
                        if g.added_big >= chaincap:
                            break
                        if x < 2 ** 64 or x.bit_length() > g.MAXBITS:
                            continue
                        if x in g.tried or x in g.ff.owners:
                            continue
                        if not g.safe(x) or not sympy.isprime(x):
                            continue
                        if S % x != 0:
                            continue
                        g.tried.add(x)
                        if ensure_chain(x) is not None:
                            g.added_big += 1
                            added += 1
                            g.ff.add_owner(x, z)
            if g.added_big >= chaincap:
                break
        print('  added chains this round', added, flush=True)
        # repair rounds propagate the new owners to the binding candidates
        for k in range(120):
            v2, a2, m2, w2 = g.step()
            if v2 > g.best_v:
                g.best_v = v2
                g.best_own = dict(g.ff.owners)
            if a2 == 0 and m2 == 0:
                break
        print('  after repair digits', len(str(g.ff.lower()[0])) - 1, flush=True)
        if added == 0 and it > 7:
            break
    v, mark = g.ff.lower()
    if v > g.best_v:
        g.best_v = v
        g.best_own = dict(g.ff.owners)
    bestf.write_text(json.dumps({'h': h, 'head': 256, 'roots': list(g.roots),
                                 'owners': sorted(g.best_own.items()),
                                 'digits': len(str(g.best_v)) - 1}))
    return g


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('h', type=int)
    ap.add_argument('--chaincap', type=int, default=10)
    ap.add_argument('--spread', type=int, default=12)
    ap.add_argument('--time', type=float, default=1800)
    a = ap.parse_args()
    job = HERE / 'Work'
    bestf = job / f'best_{a.h}.json'
    if not bestf.exists():
        g0 = Grow31.Grow(a.h, Grow31.ROOTS[a.h], head=256, maxtime=600)
        v = g0.run()
        bestf.write_text(json.dumps({'h': a.h, 'head': 256, 'roots': list(g0.roots),
                                     'owners': sorted(g0.best_own.items()),
                                     'digits': len(str(g0.best_v)) - 1}))
    g = hunt(a.h, Grow31.ROOTS[a.h], bestf, chaincap=a.chaincap,
             spread=a.spread, timelimit=a.time)
    print('HUNT h', a.h, 'best10', len(str(g.best_v)) - 1,
          'chains', g.added_big, 'own', len(g.best_own), flush=True)
    if g.best_v > 10 ** 2400:
        closed = job / f'huntclosed_{a.h}.json'
        closed.write_text(json.dumps({'h': a.h, 'head': g.ff.head, 'roots': list(g.roots),
                                      'owners': sorted(g.best_own.items()),
                                      'digits': len(str(g.best_v)) - 1}))
        print('HUNT CLOSED', a.h, flush=True)
