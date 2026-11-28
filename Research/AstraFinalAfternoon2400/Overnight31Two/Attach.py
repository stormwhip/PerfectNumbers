"""Discovery-only grower that attaches NEW ECPP-certified prime owners.

Extends the witness-repair loop: when the binding emission's stripped residual is
a prime >= 2**64, generate an ECPP chain for it (EcppGen), attach it as an owner,
and keep repairing.  Generated chains are cached and later embedded in the packet
and replayed by ForestVerify.py / Audit/Check31Forest.py.
"""
import json
import sys
import time
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(HERE), str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from PivotCheck import C  # noqa: E402
from FastForest import FastForest, sigma, sigma_odd, valuation  # noqa: E402
import sympy
import Grow31
import EcppGen

B = 10 ** 2400
CERT_CAP = 2 ** 64
GENFILE = HERE / 'ecpp_gen.json'
GEN = {}


def load_gen():
    global GEN
    if GENFILE.exists():
        raw = json.loads(GENFILE.read_text())
        GEN = {int(k): v for k, v in raw.items()}
    else:
        GEN = {}


def save_gen():
    tmp = GENFILE.with_suffix('.tmp')
    tmp.write_text(json.dumps({str(k): v for k, v in GEN.items()}, separators=(',', ':')))
    tmp.replace(GENFILE)


def ensure_chain(q, budget=240.0):
    """Return ECPP chain rows for prime q >= 2**64 (generating it if needed)."""
    if sympy.isprime(q) is False:
        return None
    if q in GEN:
        return GEN[q]
    t0 = time.time()
    rows = None
    for attempt in range(3):
        rows = EcppGen.make_chain(q)
        if rows is not None:
            break
    if rows is None:
        return None
    # verify with the frozen kernel
    try:
        cur = q
        for row in rows:
            assert row[0] == cur
            cur = C.pc.level(*row)
        assert C.pc.prime64(cur)
    except Exception:
        return None
    GEN[q] = rows
    save_gen()
    print('    +chain digits', len(str(q)), 'depth', len(rows), 'time', round(time.time() - t0, 1), flush=True)
    return rows


class Attach(Grow31.Grow):
    MAXBITS = 520

    def __init__(self, h, roots, head=64, maxtime=1800, start=None, maxnew=40):
        load_gen()
        super().__init__(h, roots, head=head, maxtime=maxtime, start=start)
        self.maxnew = maxnew
        self.added_big = 0
        self.tried = set()

    @staticmethod
    def iroot(n, k):
        if n < 2:
            return n
        x = 1 << ((n.bit_length() + k - 1) // k)
        while True:
            y = ((k - 1) * x + n // x ** (k - 1)) // k
            if y >= x:
                return x
            x = y

    def residual_factors(self, z, f, Cv, budget=0.0):
        """Fast: prime residuals, perfect powers of primes, and small composites only."""
        if Cv <= 1 or Cv.bit_length() > 900:
            return []
        if Cv < 10 ** 6:
            return []
        if sympy.isprime(Cv):
            return [Cv]
        bits = Cv.bit_length()
        out = []
        if bits <= 130:
            try:
                fac = sympy.factorint(Cv)
            except Exception:
                fac = None
            if fac and all(sympy.isprime(p) for p in fac):
                return list(fac)
            return []
        for e in (2, 3, 4, 5, 6):
            if bits * 1.0 / e > 600:
                continue
            r = self.iroot(Cv, e)
            if r > 1 and r ** e == Cv and sympy.isprime(r):
                return [r] * e
        return []

    @staticmethod
    def iroot(n, k):
        if n < 2:
            return n
        x = 1 << ((n.bit_length() + k - 1) // k)
        while True:
            y = ((k - 1) * x + n // x ** (k - 1)) // k
            if y >= x:
                return x
            x = y

    def all_divisors(self, z, f):
        base = Grow31.divisors(z, f)
        if not GEN:
            return base
        S = sigma_odd(z, f)
        out = list(base)
        for q in GEN:
            if q in self.ff.owners if hasattr(self, 'ff') else False:
                continue
            if q in out:
                continue
            if S % q == 0:
                out.append(q)
        return tuple(out)

    def try_attach(self, ff, z, f, Cv):
        """Certify and attach a prime residual (or prime factors of a composite one)."""
        if self.added_big >= self.maxnew or Cv <= 1:
            return 0
        added = 0
        S = sigma_odd(z, f)
        for p in self.residual_factors(z, f, Cv):
            if self.added_big >= self.maxnew:
                break
            if p < CERT_CAP or p in self.tried or p in ff.owners:
                continue
            if p.bit_length() > self.MAXBITS:
                continue
            if not self.safe(p) or not sympy.isprime(p):
                continue
            if S % p != 0:
                continue
            self.tried.add(p)
            if ensure_chain(p) is not None:
                self.added_big += 1
                added += 1
                ff.add_owner(p, z)
        return added

    def step(self):
        ff = self.ff
        v, mark = ff.lower()
        if v > self.best_v:
            self.best_v = v
            self.best_own = dict(ff.owners)
        wit = list(ff.witness(mark))
        wnodes = {z for (z, f, Cv) in wit}
        target = (wit[-1][0], wit[-1][1]) if wit else None
        added = moved = big = 0
        for (z, f, Cv) in wit:
            if z in self.s.rows or z in self.s.bad:
                continue
            for q in self.all_divisors(z, f):
                if not self.safe(q) or not Grow31.cert(q):
                    continue
                old = ff.owners.get(q)
                if old == z:
                    continue
                if old is not None and q in wnodes:
                    continue
                if old is None:
                    ff.add_owner(q, z)
                    added += 1
                else:
                    if ff.move_owner(q, z):
                        moved += 1
            if Cv > 1:
                for q in Grow31.factor_emission(z, f):
                    if not self.safe(q) or not Grow31.cert(q):
                        continue
                    if q in ff.owners:
                        continue
                    ff.add_owner(q, z)
                    added += 1
                if self.added_big < self.maxnew and Cv >= CERT_CAP and Cv.bit_length() <= self.MAXBITS and big < 2:
                    b = self.try_attach(ff, z, f, Cv)
                    big += b
            if big:
                self.best_own = dict(ff.owners)
                self.best_v = max(self.best_v, ff.lower()[0])
        return v, added + big, moved, len(wit)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('h', type=int)
    ap.add_argument('--heads', default='128,256')
    ap.add_argument('--time', type=float, default=600)
    ap.add_argument('--maxnew', type=int, default=25)
    a = ap.parse_args()
    job = HERE / 'Work'
    job.mkdir(exist_ok=True)
    bestf = job / f'best_{a.h}.json'
    for head in [int(x) for x in a.heads.split(',')]:
        g = Attach(a.h, Grow31.ROOTS[a.h], head=head, maxtime=a.time,
                   start=str(bestf) if bestf.exists() else None, maxnew=a.maxnew)
        v = g.run(goal=B, same_limit=200)
        print('HEAD', head, 'h', a.h, 'best10', len(str(g.best_v)) - 1,
              'own', len(g.best_own), 'newchains', g.added_big, flush=True)
        bestf.write_text(json.dumps({'h': a.h, 'head': head, 'roots': g.roots,
                                     'owners': sorted(g.best_own.items()),
                                     'digits': len(str(g.best_v)) - 1}))
        if g.best_v > B:
            closed = job / f'attclosed_{a.h}.json'
            closed.write_text(json.dumps({'h': a.h, 'head': head, 'roots': g.roots,
                                          'owners': sorted(g.best_own.items()),
                                          'digits': len(str(g.best_v)) - 1}))
            print('ATTACH CLOSED h', a.h, 'digits', len(str(g.best_v)) - 1, flush=True)
            return


if __name__ == '__main__':
    main()
