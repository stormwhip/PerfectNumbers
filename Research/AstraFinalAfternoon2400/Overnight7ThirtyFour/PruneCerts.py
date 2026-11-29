"""Rewrite passing certificates with uncertifiable primes (and subtrees) pruned."""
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
HERE = Path(__file__).resolve().parent
BAD = set(int(x) for x in json.loads((HERE / 'Work' / 'Badprimes.json').read_text()))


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
    # also drop any node that is not reachable from the surviving roots later
    return {q: z for q, z in owners.items() if q not in drop}, len(drop)


def main(head=64):
    for path in sorted((HERE / 'Work' / 'certs').glob('*.json')):
        d = json.loads(path.read_text())
        f = d['f']
        if not (d.get('bound_C', 0) > 2400):
            continue
        roots = [int(x) for x in d['roots']]
        roots = [r for r in roots if r not in BAD]
        owners = {int(q): int(z) for q, z in d['owners']}
        pruned, ndrop = prune(owners, BAD)
        hd = int(d.get('head', head))
        s = C.State([(7, 34), (T, f)])
        a = C.Forest(s, roots, sorted(pruned.items()), hd).lower()[0]
        b = exact_absence_bound([(7, 34), (T, f)], roots,
                                sorted(pruned.items()), hd, (19,), B)
        ok = min(a, b) > B
        print('f %2d dropped %d  C10 %d abs10 %d PASS %s'
              % (f, ndrop, len(str(a)) - 1, len(str(b)) - 1, ok), flush=True)
        if not ok:
            continue
        cert = {'f': f, 'head': hd, 'roots': roots,
                'owners': [[q, z] for q, z in sorted(pruned.items())],
                'bound_C': len(str(a)) - 1,
                'bound_absence': len(str(b)) - 1}
        path.write_text(json.dumps(cert, separators=(',', ':')))
        best = HERE / 'Work' / f'best_{f}.json'
        best.write_text(json.dumps({'f': f, 'head': hd, 'roots': roots,
                                    'owners': cert['owners']},
                                   separators=(',', ':')))
        print('  rewrote', path.name, flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 64)
