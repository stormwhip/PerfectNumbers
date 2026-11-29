"""Discovery-only: compact union ownership graph + certified prime pool from harvested trees."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from PivotCheck import C  # noqa: E402
import sympy

CERT_CAP = 2 ** 64


def main():
    trees = json.loads((HERE / 'forest_harvest.json').read_text())
    parent = {}
    roots = set()
    nodes = set()
    for t in trees:
        for q, z in t['owners']:
            if q > 2 and z > 2 and q not in parent:
                parent[q] = z
            nodes.add(q)
            nodes.add(z)
        for z in t['roots']:
            if z > 2:
                roots.add(z)
                nodes.add(z)
    keys = {int(x) for x in (HERE / 'ecpp_keys.txt').read_text().split()}
    pool = set()
    for q in nodes:
        if q < CERT_CAP:
            if sympy.isprime(q):
                pool.add(q)
        elif q in keys:
            pool.add(q)
    # certified primes not in trees are still valid children if they divide an emission
    for q in keys:
        if q < 2 ** 64:
            pool.add(q)
    (HERE / 'union_graph.json').write_text(
        json.dumps({'parent': {str(k): v for k, v in parent.items()},
                    'roots': sorted(roots)}, separators=(',', ':')))
    (HERE / 'pool.txt').write_text('\n'.join(map(str, sorted(pool))))
    print('edges', len(parent), 'nodes', len(nodes), 'pool', len(pool))


if __name__ == '__main__':
    main()
