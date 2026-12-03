"""Discovery only: mine frozen owner hints and cyclotomic candidate roots."""
import argparse
import json
from pathlib import Path
from collections import defaultdict
import sys

from Replay import C, Q, B, HERE, R, DONOR, domain


def main():
    sys.set_int_max_str_digits(0)
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('values', type=int, nargs='*')
    a.add_argument('--limit', type=int, default=25000)
    args = a.parse_args()
    fs = args.values or domain()[0]
    sys.path.insert(0, str(HERE.parent / 'LowKeys'))
    from Donors import compute_factors, donors, data
    labels, adj, ecpp = donors()
    for z in (DONOR,):
        old = data(z)
        for t in (r['tree'] for r in old['records']):
            labels.update(t.get('roots', []))
            for q, p in t.get('owners', []):
                adj.setdefault(p, set()).add(q)
                labels.add(q)
        ecpp.update({int(q): chain for q, chain in old['ecpp'].items()})
    labels.update(ecpp)
    print('DONORS', len(labels), len(ecpp), flush=True)
    work = HERE / 'Work'
    work.mkdir(exist_ok=True)
    for f in fs:
        state = C.State([(7, 24), (Q, f)])
        candidates = set(compute_factors(Q, f, args.limit))
        roots = {q for q in labels | candidates | {2551, 2801} if q not in state.rows and state.D % q == 0}
        seen = set(roots)
        owners = []
        todo = sorted(seen)
        while todo and len(seen) < 5000:
            z = todo.pop()
            for child in sorted(adj.get(z, ())):
                if child not in seen and child not in state.rows and child not in state.bad and state.D % child:
                    if child < 2**64 and not C.pc.prime64(child) or child >= 2**64 and child not in ecpp:
                        continue
                    seen.add(child)
                    owners.append((child, z))
                    todo.append(child)
        rs = sorted(roots)
        cert = {'f': f, 'roots': rs, 'owners': owners, 'head': 20,
                'ecpp': {str(q): ecpp[q] for q in seen if q in ecpp},
                'needs': sorted(q for q in rs if q >= 2**64 and q not in ecpp)}
        forest = C.Forest(state, rs, owners, cert['head'])
        val, mark = forest.lower()
        print(f, 'roots', len(rs), 'edges', len(owners), 'floor', len(str(val))-1,
              'strict', val > B, 'mark', mark, 'needs', list(map(lambda x: len(str(x)), cert['needs'])), flush=True)
        (work / f'discover{f}.json').write_text(json.dumps(cert), encoding='ascii')


if __name__ == '__main__':
    main()
