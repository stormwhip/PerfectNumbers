"""Replay curated frozen cases with the combined cached checker; decimal digits only."""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from K712 import *


def replay_case(name, tag, use_abs=False, verbose=True):
    d = json.loads((NB / name).read_bytes())
    ck = prime_checker()
    row = d['rows'][tag]
    case = row['cases']['0'] if 'cases' in row else row
    pk = space()[tag]
    bad = tuple(case.get('bad', []))
    s0 = C.State(pk)
    s = C.State(pk, absent=tuple(b for b in bad if b != 19))
    assert not s.conflict
    roots = case['roots']
    edges = [tuple(e) for e in case.get('change', [])]
    head = case.get('head', 64)
    t0 = time.time()
    C.validate_forest(s, roots, edges, head, ck)
    a = C.Forest(s, roots, edges, head).lower()[0]
    b = None
    if use_abs:
        b = A.exact_absence_bound(pk, roots, edges, head, s.bad, B)
    print(f'{name} {tag}: roots={len(roots)} edges={len(edges)} head={head} bad={bad} '
          f'base_bits={s.base.bit_length()} n={sum(e%2 for p,e in pk)} '
          f'comp_digits={len(str(a)) - 1}' + (f' abs_digits={len(str(b)) - 1}' if b else '') +
          f' {time.time()-t0:.1f}s', flush=True)
    return a


if __name__ == '__main__':
    assert __debug__
    for name, tag in [('Pack1.json', '12,2,20'), ('Pack1.json', '12,2,100'),
                      ('Donors1.json', '42,10,106'), ('Pack2.json', '42,10,178')]:
        try:
            replay_case(name, tag)
        except Exception as ex:
            print('FAIL', name, tag, type(ex).__name__, str(ex)[:300], flush=True)
