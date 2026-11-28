"""Size-capped broad harvest of candidate primes, edges and ECPP chains.

Discovery only.  Huge packets are skipped (they do not carry new activation
relations beyond the same root families).
"""
import gzip
import json
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
DIRS = ['AstraFinalAfternoon2400', 'NightSevenForest', 'Session20261126',
        'ElevenThirteen', 'ThreeChainNext', 'RootFiveNext']
OUT = Path(__file__).resolve().parent / 'union_edges2.json'
CAP = 2_200_000


def collect(obj, parent, roots, nodes, depth=0):
    if depth > 40 or not isinstance(obj, (dict, list)):
        return
    if isinstance(obj, list):
        return
    if isinstance(obj.get('owners'), list):
        own = obj['owners']
        if all(isinstance(a, (list, tuple)) and len(a) == 2 for a in own) and own:
            for q, z in own:
                if isinstance(q, int) and isinstance(z, int) and q > 2 and z > 2:
                    parent.setdefault(q, z)
                    nodes.add(q)
                    nodes.add(z)
    if isinstance(obj.get('roots'), list):
        for z in obj['roots']:
            if isinstance(z, int) and z > 2:
                roots.add(z)
                nodes.add(z)
    for k in ('tree', 'cases', 'leaf'):
        v = obj.get(k)
        if isinstance(v, dict):
            collect(v, parent, roots, nodes, depth + 1)
        elif isinstance(v, list):
            for x in v:
                collect(x, parent, roots, nodes, depth + 1)
    rec = obj.get('records')
    if isinstance(rec, list):
        for x in rec:
            collect(x, parent, roots, nodes, depth + 1)


def main():
    parent, roots, nodes, ecpp = {}, set(), set(), {}
    files = []
    for d in DIRS:
        p = R / d
        if p.exists():
            files.extend(f for f in p.rglob('*.json.gz') if f.stat().st_size <= CAP)
    print('files', len(files), flush=True)
    t0 = time.time()
    bad = skipped = 0
    for i, path in enumerate(files):
        try:
            d = json.loads(gzip.decompress(path.read_bytes()))
        except Exception:
            bad += 1
            continue
        if not isinstance(d, dict):
            skipped += 1
            continue
        ec = d.get('ecpp')
        if isinstance(ec, dict):
            for k, v in ec.items():
                try:
                    kk = int(k)
                except Exception:
                    continue
                if kk >= 2 ** 64:
                    ecpp.setdefault(kk, v)
        collect(d, parent, roots, nodes)
        if i and i % 500 == 0:
            print('..', i, 'nodes', len(nodes), 'edges', len(parent),
                  'ecpp', len(ecpp), '%.0fs' % (time.time() - t0), flush=True)
    print('done', len(files), 'bad', bad, 'nodes', len(nodes),
          'edges', len(parent), 'roots', len(roots), 'ecpp', len(ecpp),
          '%.1fs' % (time.time() - t0), flush=True)
    OUT.write_text(json.dumps(
        {'parent': {str(k): v for k, v in parent.items()},
         'roots': sorted(roots), 'nodes': sorted(nodes),
         'ecpp_keys': sorted(str(k) for k in ecpp)}, separators=(',', ':')))


if __name__ == '__main__':
    main()
