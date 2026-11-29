"""Branch value report for the roots of a saved tree at a chosen head."""
from math import gcd
import json
import sys
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation'),
                str(Path(__file__).resolve().parent)]
from PivotCheck import C, B
import FastForest

T = 77192844961


def branches(ff, z, h):
    out = []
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
                out.append((len(str(value)) - 1, f, int(sp),
                            len(str(Cv)) - 1, len(str(size)) - 1,
                            len(ff.kids[z])))
            f += step
    out.sort()
    return out


def main(path, head):
    d = json.loads(Path(path).read_text())
    f = d['f']
    roots = [int(x) for x in d['roots']]
    owners = [(int(q), int(z)) for q, z in d['owners']]
    s = C.State([(7, 34), (T, f)])
    ff = FastForest.FastForest(s, roots, owners, head, record=False)
    ff.head = head
    v, mark = ff.lower()
    print('f', f, 'head', head, 'bound10', len(str(v)) - 1, 'mark', mark)
    for z, h in ff.c.items():
        bs = branches(ff, z, h)
        print('root', z, 'node0', len(str(ff.node(z, h, 0))) - 1,
              'node1', len(str(ff.node(z, h, 1))) - 1, flush=True)
        for row in bs[:8]:
            print('   val10 %4d f %3d euler %d C10 %3d size10 %4d kids %d'
                  % row, flush=True)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 64)
