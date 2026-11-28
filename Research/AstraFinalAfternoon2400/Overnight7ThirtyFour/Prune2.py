"""Test pruning uncertifiable primes (and their subtrees) from a forest."""
import json
import sys
from pathlib import Path

sys.setrecursionlimit(300000)
R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from PivotCheck import C, B
from MaskedForest import exact_absence_bound

T = 77192844961
BAD = [212856423213862115399051432751274645920295326778622816156784765414151641249725798907013922924140142266457,
       294422286970794514308030141919406855627092156875096537120752147644287682998217390614512045435865071774998511]
HERE = Path(__file__).resolve().parent


def prune(owners, banned):
    kids = {}
    for q, z in owners.items():
        kids.setdefault(z, []).append(q)
    drop = set()
    stack = [p for p in banned if p in owners]
    while stack:
        q = stack.pop()
        if q in drop:
            continue
        drop.add(q)
        stack.extend(kids.get(q, ()))
    return {q: z for q, z in owners.items() if q not in drop}, len(drop)


def main(head=64):
    for path in sorted((HERE / 'Work' / 'certs').glob('*.json')):
        d = json.loads(path.read_text())
        f = d['f']
        if not (d.get('bound_C', 0) > 2400):
            continue
        roots = [int(x) for x in d['roots']]
        owners = {int(q): int(z) for q, z in d['owners']}
        pruned, ndrop = prune(owners, BAD)
        s = C.State([(7, 34), (T, f)])
        a = C.Forest(s, roots, sorted(pruned.items()), head).lower()[0]
        b = exact_absence_bound([(7, 34), (T, f)], roots,
                                sorted(pruned.items()), head, (19,), B)
        print('f %2d dropped %4d  C10 %4d  abs10 %4d  PASS %s'
              % (f, ndrop, len(str(a)) - 1, len(str(b)) - 1,
                 min(a, b) > B), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 64)
