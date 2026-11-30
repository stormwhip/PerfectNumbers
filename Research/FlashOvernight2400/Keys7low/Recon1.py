"""Recon: where do the closed Low18 forest bounds come from?"""
import gzip
import json
import sys
from math import gcd
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path.insert(0, str(R / 'Session20261126'))
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Overnight31Two'))
sys.path.insert(0, str(R / 'Nov25/Compose'))
from Compose import State  # noqa: E402
from FastForest import FastForest  # noqa: E402
from PivotCheck import exact_leaf, floor10, B  # noqa: E402

E, P = 18, 4534166740403
raw = json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))
cases = raw['cases']


def val_at(n, q):
    c = 0
    while n % q == 0:
        n //= q
        c += 1
    return c


for h in (10, 16, 20, 92):
    row = cases[str(h)]
    roots, owners, head = row['roots'], [tuple(e) for e in row['owners']], row['head']
    s = State([(7, E), (P, h)])
    D = s.D
    print('h', h, 'D bits', D.bit_length(), 'base bits', s.base.bit_length(),
          'roots', len(roots), 'owners', len(owners), 'head', head, flush=True)
    ff = FastForest(s, roots, owners, head)
    v, mark = ff.lower()
    print('   bound bits', v.bit_length(), 'floor', floor10(v), 'base frac', flush=True)
    tot = 1
    for q in roots:
        c = max(1, val_at(D, q))
        cell = ff.node(q, c, 0)
        tot *= cell
        print('   root digits', len(str(q)), 'v_D', c, 'cell bits', cell.bit_length(),
              'root mod4', q % 4, flush=True)
    print('   product roots bits', tot.bit_length(), 'base bits', ff.base.bit_length(), flush=True)
