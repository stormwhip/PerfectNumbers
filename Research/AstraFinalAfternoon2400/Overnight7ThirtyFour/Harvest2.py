"""Broad harvest: union of candidate primes, ownership edges and ECPP chains from
every sealed packet under selected research subdirectories.  Discovery only.
"""
from functools import cache
import gzip
import json
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
DIRS = ['AstraFinalAfternoon2400', 'NightSevenForest', 'Session20261126',
        'FinalNight2400', 'Night2400', 'NightLowRoute', 'Nov25', 'Midday',
        'ThreeChainNext', 'RootFiveNext', 'GapSupply2400', 'MiddayFive',
        'FinalSprint', 'NightMerge', 'NightOrder', 'NightUniformReview',
        'NightFive', 'MiddaySupport', 'MiddayGraph', 'Three', 'P3I00193Review']
OUT = Path(__file__).resolve().parent / 'union_edges2.json'
ROOT_PRIME = 7


def walk_obj(obj, parent, roots, nodes):
    """Collect ownership edges / roots from any JSON shape that carries them."""
    if isinstance(obj, dict):
        if 'owners' in obj and isinstance(obj['owners'], list):
            own = obj['owners']
            if own and all(isinstance(a, (list, tuple)) and len(a) == 2 for a in own):
                for q, z in own:
                    if isinstance(q, int) and isinstance(z, int) and q > 2 and z > 2:
                        parent.setdefault(q, z)
                        nodes.add(q)
                        nodes.add(z)
        if 'roots' in obj and isinstance(obj['roots'], list):
            for z in obj['roots']:
                if isinstance(z, int) and z > 2:
                    roots.add(z)
                    nodes.add(z)
        if 'tree' in obj:
            walk_obj(obj['tree'], parent, roots, nodes)
        if 'cases' in obj and isinstance(obj['cases'], dict):
            for v in obj['cases'].values():
                walk_obj(v, parent, roots, nodes)
        if 'leaf' in obj:
            walk_obj(obj['leaf'], parent, roots, nodes)
        for k, v in obj.items():
            if k in ('ecpp', 'tree', 'cases', 'leaf', 'owners', 'roots'):
                continue
            if isinstance(v, (dict, list)):
                walk_obj(v, parent, roots, nodes)


def main():
    parent = {}
    roots = set()
    nodes = set()
    ecpp = {}
    files = []
    for d in DIRS:
        p = R / d
        if p.exists():
            files.extend(p.rglob('*.json.gz'))
    print('files', len(files), flush=True)
    t0 = time.time()
    bad = 0
    for i, path in enumerate(files):
        try:
            raw = path.read_bytes()
            d = json.loads(gzip.decompress(raw))
        except Exception:
            bad += 1
            continue
        if isinstance(d, dict) and 'ecpp' in d and isinstance(d['ecpp'], dict):
            for k, v in d['ecpp'].items():
                try:
                    kk = int(k)
                except Exception:
                    continue
                if kk >= 2 ** 64:
                    ecpp.setdefault(kk, v)
        walk_obj(d, parent, roots, nodes)
        if i % 1000 == 0 and i:
            print('..', i, 'nodes', len(nodes), 'edges', len(parent),
                  'ecpp', len(ecpp), '%.0fs' % (time.time() - t0), flush=True)
    print('done files', len(files), 'bad', bad, 'nodes', len(nodes),
          'edges', len(parent), 'roots', len(roots), 'ecpp', len(ecpp),
          '%.1fs' % (time.time() - t0), flush=True)
    OUT.write_text(json.dumps(
        {'parent': {str(k): v for k, v in parent.items()},
         'roots': sorted(roots),
         'nodes': sorted(nodes),
         'ecpp_keys': sorted(str(k) for k in ecpp)}, separators=(',', ':')))


if __name__ == '__main__':
    main()
