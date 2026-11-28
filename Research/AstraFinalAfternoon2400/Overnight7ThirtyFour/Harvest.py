"""Harvest the union of parent edges and ECPP chains from every sealed root-34 packet.

The activation relation q | sigma(z,e) is independent of the first exponent, so
ownership edges transfer across exact first fibers; only the compelled root set
changes (it is read from each target's exact D).  Discovery only.
"""
from functools import lru_cache
from math import gcd, prod
import gzip
import json
import sys
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
PROP = R / 'AstraFinalAfternoon2400/Propagation'
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from PivotCheck import C, B
from Propagation import sigma, val
import sympy

T = 77192844961
P = [(7, 34)]
FIXED = (29, 2801, 4733, 2127431041)

PACKS = ('orbit48root34a', 'orbit48root34b', 'orbit48root34c',
         'orbit48root34d', 'orbit48root34e', 'orbit48root34f',
         'orbit48root34m')


def load_packets():
    parent = {}
    ecpp = {}
    root_primes = set()
    for tag in PACKS:
        path = PROP / f'Reserved438x12-{tag}.json.gz'
        raw = path.read_bytes()
        d = json.loads(gzip.decompress(raw))
        for k, v in d['ecpp'].items():
            ecpp.setdefault(int(k), v)
        for rec in d['records']:
            t = rec['tree']
            if t.get('type') != 'forest':
                continue
            root_primes.update(int(p) for p in t['roots'])
            for q, z in t['owners']:
                parent.setdefault(int(q), int(z))
        print('loaded', tag, 'records', len(d['records']),
              'ecpp', len(d['ecpp']), 'edges so far', len(parent), flush=True)
    return parent, ecpp, root_primes


def state(rows):
    return C.State([tuple(r) for r in rows])


def main():
    parent, ecpp, root_primes = load_packets()
    print('union edges', len(parent), 'ecpp', len(ecpp),
          'union roots', len(root_primes), flush=True)
    primes = set(parent) | set(parent.values()) | root_primes
    print('union primes', len(primes), 'bits distribution',
          sorted({p.bit_length() // 16 * 16 for p in primes}), flush=True)
    Path(__file__).with_name('union_edges.json').write_text(
        json.dumps({'parent': {str(k): v for k, v in parent.items()},
                    'roots': sorted(root_primes),
                    'ecpp_keys': sorted(str(k) for k in ecpp)},
                   separators=(',', ':')))


if __name__ == '__main__':
    main()
