"""Deep diagnostic: why is a particular exponent chosen for a sealed forest node?"""
from math import gcd, prod
import gzip
import json
import sys
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from PivotCheck import C, B
from Propagation import sigma, val


def branch(F, s, z, h, limit=12):
    U2 = F.U2[z]
    out = []
    for sp in (False, True):
        if sp and (s.fixed_euler or z % 4 != 1 or gcd(z + 1, prod(s.bad)) > 1):
            continue
        step = 4 if sp else 2
        f = h + ((1 - h) % 4 if sp else h % 2)
        while 1 <= f <= 4000:
            size = z ** f
            S = sigma(z, f) // (2 if sp else 1)
            Cv = S
            while (g := gcd(Cv, F.U)) > 1:
                Cv //= g
            live = gcd(S, U2)
            ch = []
            value = size * Cv
            for q in F.kids[z]:
                if live > 1 and live % q == 0:
                    a = val(S, q)
                    full = F.node(q, a, 0)
                    value *= full
                    ch.append((q, a, len(str(full)) - 1))
            out.append((len(str(value)) - 1, z, f, sp, len(str(Cv)) - 1, ch))
            f += step
            if len(out) > 60:
                break
    out.sort()
    return out


def main(tag, idx=0):
    d = json.loads(gzip.decompress(
        (R / f'AstraFinalAfternoon2400/Propagation/Reserved438x12-{tag}.json.gz').read_bytes()))
    r = d['records'][idx]
    rows = list(map(tuple, r['P']))
    t = r['tree']
    s = C.State(rows)
    F = C.Forest(s, t['roots'], t['owners'], t['head'], record=True)
    v, mark = F.lower()
    print('bound', len(str(v)) - 1, 'mark', mark)
    for z in (5, 11, 29, 1871, 2801, 4733, 3645731, 2127431041):
        if z not in s.rows:
            print('node', z, 'h', F.c.get(z))
            for row in branch(F, s, z, F.c[z])[:6]:
                print('   ', row)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)
