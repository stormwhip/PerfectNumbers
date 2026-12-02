"""Discovery-only candidate growth from minimizing exact witnesses."""
import argparse
from collections import defaultdict
import json
import sys

from Replay import C, Q, B, HERE, sigma


def main():
    sys.set_int_max_str_digits(0)
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('f', type=int)
    a.add_argument('--rounds', type=int, default=10)
    a.add_argument('--limit', type=int, default=30000)
    opts = a.parse_args()
    sys.path.insert(0, str(HERE.parent / 'LowKeys'))
    from Donors import compute_factors
    w = HERE / 'Work'
    f = opts.f
    obj = json.loads((w / f'discover{f}.json').read_bytes())
    roots, ed, head = obj['roots'], obj['owners'], obj['head']
    state = C.State([(7,24),(Q,f)])
    seen = set(roots) | {q for q, z in ed}
    examined = set()
    for i in range(opts.rounds):
        forest = C.Forest(state, roots, ed, head, record=True)
        m, q = forest.lower()
        print(f, i, 'floor', len(str(m))-1, 'edges', len(ed), flush=True)
        (w / f'grow{f}.json').write_text(json.dumps(obj), encoding='ascii')
        if m > B:
            return
        before = len(ed)
        witness = sorted(forest.witness(q), key=lambda row: (len(str(row[2])), row[0]), reverse=True)
        for z, h, c in witness:
            if (z,h) in examined or c < 2 or z.bit_length()*h > 1600:
                continue
            examined.add((z,h))
            extra = sorted(set(compute_factors(z,h,opts.limit)) - seen - set(state.rows) - set(state.bad))
            for p in extra:
                if state.D % p == 0:
                    roots.append(p)
                else:
                    ed.append((p,z))
                seen.add(p)
            print(f, 'witness', len(str(z)), h, 'new', [len(str(p)) for p in extra], flush=True)
        if len(ed) == before:
            return


if __name__ == '__main__':
    main()
