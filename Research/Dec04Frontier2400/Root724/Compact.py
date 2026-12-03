"""Discovery-only: shrink a winning candidate to a small independently replayable forest."""
from collections import defaultdict
import argparse
import json
import sys

from Replay import C, Q, B, HERE


def compact(f, obj, rounds=80):
    st = C.State([(7,24),(Q,f)])
    roots, all_edges, head = obj['roots'], dict(obj['owners']), obj['head']
    children = defaultdict(list)
    for q, z in all_edges.items():
        children[z].append(q)
    chosen = set()
    for i in range(rounds):
        edges = sorted((q, all_edges[q]) for q in chosen)
        forest = C.Forest(st, roots, edges if i else obj['owners'], head, record=True)
        value, mark = forest.lower()
        print(f, i, 'floor', len(str(value))-1, 'chosen edges', len(chosen), flush=True)
        if i and value > B:
            labels = set(roots) | chosen
            chains = {q: rows for q, rows in obj['ecpp'].items() if int(q) in labels}
            return {'f':f, 'key':[7,24], 'roots':sorted(roots), 'owners':edges, 'head':head,
                    'floor':len(str(value))-1, 'ecpp':chains,
                    'needs':sorted(q for q in labels if q >= 2**64 and str(q) not in chains)}
        add = set()
        for z, h, _ in forest.witness(mark):
            if z in children:
                s = C.sig_odd(z,h)
                add.update(q for q in children[z] if s%q == 0)
            if z in all_edges:
                add.add(z)
        if not add-chosen:
            break
        chosen |= add
    raise ValueError(f'could not compact forest for f={f}')


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('fs', type=int, nargs='+')
    args = p.parse_args()
    w = HERE / 'Work'
    for f in args.fs:
        d = json.loads((w/f'grow{f}.json').read_bytes())
        obj = compact(f, d)
        (w/f'compact{f}.json').write_text(json.dumps(obj), encoding='ascii')


if __name__ == '__main__':
    main()
