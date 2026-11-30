"""Sanity: the incremental FF clone must equal the frozen Compose.Forest.lower on real cases."""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Growth import *
from K712 import C, A, space

def test(name, tag, mask='0'):
    d = json.loads((NB / name).read_bytes())
    ck = prime_checker()
    case = d['rows'][tag]['cases'][mask]
    pk = space()[tag]
    bad = tuple(b for b in case['bad'] if b != 19)
    s = C.State(pk, absent=bad)
    roots = case['roots']
    edges = [tuple(e) for e in case['change']]
    head = case['head']
    t0 = time.time()
    C.validate_forest(s, roots, edges, head, ck)
    a = C.Forest(s, roots, edges, head).lower()[0]
    t1 = time.time()
    ff = FF(s, roots, dict(edges), head)
    b, mark = ff.lower()
    t2 = time.time()
    print(name, tag, 'compose_digits', len(str(a)) - 1, f'({t1-t0:.1f}s)',
          'ff_digits', len(str(b)) - 1, f'({t2-t1:.1f}s)', 'EQUAL' if a == b else 'DIFF', flush=True)
    assert a == b

if __name__ == '__main__':
    assert __debug__
    test('Pack1.json', '12,2,20')
    test('Donors1.json', '42,10,106')
