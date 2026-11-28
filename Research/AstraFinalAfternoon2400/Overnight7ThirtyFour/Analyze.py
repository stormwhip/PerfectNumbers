"""Analyse an existing sealed forest: chosen exponents and activation witnesses."""
from functools import cache
from math import gcd, prod
import gzip
import json
import sys
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'RootFiveNext')]
from PivotCheck import C, B
from MaskedForest import exact_absence_bound
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Propagation'))
from Propagation import sigma, val


def load(tag):
    p = R / f'AstraFinalAfternoon2400/Propagation/Reserved438x12-{tag}.json.gz'
    return json.loads(gzip.decompress(p.read_bytes()))


def main(tag, idx=0):
    d = load(tag)
    r = d['records'][idx]
    rows = list(map(tuple, r['P']))
    t = r['tree']
    s = C.State(rows)
    print('rows', rows, 'roots', len(t['roots']), 'owners', len(t['owners']), 'head', t['head'])
    F = C.Forest(s, t['roots'], t['owners'], t['head'], record=True)
    print('F.base bits', F.base.bit_length(), 'X bits', s.X.bit_length(),
          'D bits', s.D.bit_length())
    print('F.c (root required exps):', {z: h for z, h in F.c.items()})
    v, mark = F.lower()
    print('bound floor10', len(str(v)) - 1, 'mark', mark)
    wit = list(F.witness(mark))
    print('witness nodes', len(wit))
    parent = {}
    for z, f, Cv in wit:
        for q in F.kids[z]:
            e = val(sigma(z, f), q)
            if e:
                parent[q] = (z, f, e)
    for z, f, Cv in wit:
        par = parent.get(z)
        print('  node', z, 'bits', z.bit_length(), 'exp', f,
              'costdec', len(str(Cv)) - 1, 'parent', par)
    print('total log2 bound', v.bit_length())


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)
