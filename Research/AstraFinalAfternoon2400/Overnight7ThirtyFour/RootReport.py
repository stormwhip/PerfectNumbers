"""Root charge report for a discovered forest (discovery only)."""
from math import gcd, prod
import sys
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation'),
                str(Path(__file__).resolve().parent)]
from PivotCheck import C, B
import FastForest
import FastGrow


def branches(ff, z, h):
    out = []
    size, Cv = ff.entry(z, h)
    # ordinary and Euler classes
    for sp in (False, True):
        if sp and (ff.s.fixed_euler or not ff.euler(z)):
            continue
        step = 4 if sp else 2
        f = h + ((1 - h) % 4 if sp else h % 2)
        cnt = 0
        while cnt < ff.head:
            size, Cv = ff.entry(z, f)
            if size >= B:
                break
            if ff.permitted(z, f):
                cnt += 1
                S = FastForest.sigma_odd(z, f)
                value = size * Cv
                live = gcd(S, ff.U2[z])
                for q in (ff.kids[z] if live > 1 else ()):
                    if live % q:
                        continue
                    value *= ff.node(q, FastForest.valuation(S, q), 0)
                out.append((len(str(value)) - 1, f, int(sp), len(str(Cv)) - 1,
                            len(ff.kids[z])))
            f += step
    out.sort()
    return out


def main(f, head=16, rounds=120):
    g = FastGrow.Grow(f, head, verbose=False)
    v = g.run(rounds)
    print('f', f, 'bound10', len(str(v)) - 1, 'own', len(g.ff.owners), flush=True)
    ff = g.ff
    # rebuild from best
    ff = FastForest.FastForest(g.s, g.roots,
                               sorted(g.best_own.items()), head, record=True)
    v, mark = ff.lower()
    print('best bound10', len(str(v)) - 1, 'F.base10', len(str(ff.base)) - 1,
          'product need digits', 2400 - (len(str(ff.base)) - 1), flush=True)
    tot = 0
    for z, h in ff.c.items():
        bs = branches(ff, z, h)
        print('root', z, 'h', h, 'min branches:', bs[:5], flush=True)
        tot += bs[0][0]
    print('sum of root min logs', tot, flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 78,
         int(sys.argv[2]) if len(sys.argv) > 2 else 16)
