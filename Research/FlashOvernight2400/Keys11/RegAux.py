"""Regenerate aux48_{4,12,16}.json with the forced second pivot included as a root (and BFS)."""
import sys, json
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
import Cell48
from Cell48 import C, T, K, pool, PACKS

P4 = (14359861, 2883384765783861777726991, K[4])


def build(f, extra_roots=()):
    s = C.State([(11, 48), (T, f)])
    edges0, childset, parentset = pool(tuple(PACKS))
    vertices = parentset | childset | set(extra_roots) | {K[f]}
    roots = sorted(y for y in vertices if s.D % y == 0 and y not in s.rows and y not in s.bad)
    adj = {}
    for q, z in edges0:
        adj.setdefault(z, []).append(q)
    seen = set(roots)
    kids = {}
    stack = list(roots)
    while stack:
        z = stack.pop()
        for q in adj.get(z, ()):
            if q in seen or q in s.rows or q in s.bad:
                continue
            seen.add(q)
            kids.setdefault(z, []).append(q)
            stack.append(q)
    edges = [(q, z) for z, qs in kids.items() for q in qs]
    return s, roots, edges


def main():
    for f, extra in ((4, P4), (12, ()), (16, ())):
        s, roots, edges = build(f, extra)
        rec = dict(first=f, pivot=K[f], roots=roots,
                   owners=[[q, z] for q, z in edges], head=96)
        (H / 'certs' / f'aux48_{f}.json').write_text(json.dumps(rec, separators=(',', ':')) + '\n')
        print('aux', f, 'roots', len(roots), 'edges', len(edges), 'r in roots', K[f] in roots, flush=True)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
