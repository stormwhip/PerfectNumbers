"""Clean certificates: drop any invalid node (q<=2, q in prefix/bans) and its
subtree, then re-score; rewrite only when both recurrences stay strict."""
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
import sympy

T = 77192844961
HERE = Path(__file__).resolve().parent


def main(head=64):
    nfix = 0
    for path in sorted((HERE / 'Work' / 'certs').glob('*.json')):
        d = json.loads(path.read_text())
        f = d['f']
        if not (d.get('bound_C', 0) > 2400):
            continue
        rows = {(7, 34), (T, f)}
        roots = [int(x) for x in d['roots']]
        bad = set(int(x) for x in json.loads(
            (HERE / 'Work' / 'Badprimes.json').read_text()))
        roots = [r for r in roots if r not in bad]
        owners = {int(q): int(z) for q, z in d['owners']}
        forbidden = {7, T, 19}
        banned = {q for q in owners if q <= 2 or q in forbidden or
                  not sympy.isprime(q)}
        banned |= {q for q in owners if q in set(roots)}
        # also any node equal to a root is wrong; roots must be prime >2
        bad_roots = [p for p in roots if p <= 2 or p in (7, T, 19) or
                     not sympy.isprime(p)]
        if bad_roots:
            print('f', f, 'BAD ROOTS', bad_roots, flush=True)
            continue
        kids = {}
        for q, z in owners.items():
            kids.setdefault(z, []).append(q)
        drop = set()
        stack = list(banned)
        while stack:
            q = stack.pop()
            if q in drop:
                continue
            drop.add(q)
            stack.extend(kids.get(q, ()))
        pruned = {q: z for q, z in owners.items()
                  if q not in drop and z not in drop}
        hd = int(d.get('head', head))
        s = C.State([(7, 34), (T, f)])
        a = C.Forest(s, roots, sorted(pruned.items()), hd).lower()[0]
        b = exact_absence_bound([(7, 34), (T, f)], roots,
                                sorted(pruned.items()), hd, (19,), B)
        ok = min(a, b) > B
        print('f %2d dropped %d  C10 %d abs10 %d PASS %s'
              % (f, len(drop), len(str(a)) - 1, len(str(b)) - 1, ok), flush=True)
        if not ok or not drop:
            continue
        cert = {'f': f, 'head': hd, 'roots': roots,
                'owners': [[q, z] for q, z in sorted(pruned.items())],
                'bound_C': len(str(a)) - 1,
                'bound_absence': len(str(b)) - 1}
        path.write_text(json.dumps(cert, separators=(',', ':')))
        (HERE / 'Work' / f'best_{f}.json').write_text(
            json.dumps({'f': f, 'head': hd, 'roots': roots,
                        'owners': cert['owners']}, separators=(',', ':')))
        nfix += 1
        print('  rewrote', path.name, flush=True)
    print('rewritten', nfix, flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 64)
