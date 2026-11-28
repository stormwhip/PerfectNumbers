"""Cross-check FastForest.lower() against Compose.Forest.lower() on sealed data."""
import gzip
import json
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation'),
                str(Path(__file__).resolve().parent)]
from PivotCheck import C, B
from FastForest import FastForest

HERE = Path(__file__).resolve().parent


def check_packet(tag, head=None):
    d = json.loads(gzip.decompress(
        (R / f'AstraFinalAfternoon2400/Propagation/Reserved438x12-{tag}.json.gz').read_bytes()))
    for rec in d['records']:
        rows = list(map(tuple, rec['P']))
        t = rec['tree']
        h = head or t['head']
        s = C.State(rows)
        t0 = time.time()
        ref = C.Forest(s, t['roots'], t['owners'], h).lower()[0]
        t1 = time.time()
        ff = FastForest(s, t['roots'], t['owners'], h)
        got = ff.lower()[0]
        t2 = time.time()
        print(tag, rows[-1], 'head', h, 'match', ref == got,
              'ref10', len(str(ref)) - 1, 'fast10', len(str(got)) - 1,
              'ref %.2fs fast %.2fs' % (t1 - t0, t2 - t1), flush=True)
        assert ref == got, (ref, got)


def check_transplant(f, head):
    d = json.loads((HERE / 'union_edges.json').read_text())
    parent = {int(k): v for k, v in d['parent'].items()}
    roots_set = set(d['roots'])
    s = C.State([(7, 34), (77192844961, f)])
    cand = (set(parent) | set(parent.values()) | roots_set) - set(s.rows) - set(s.bad)
    roots = sorted(p for p in cand if s.D % p == 0)
    kids = {}
    for q, z in parent.items():
        kids.setdefault(z, []).append(q)
    own = {}
    valid = set(roots)
    stack = list(roots)
    while stack:
        z = stack.pop()
        for q in kids.get(z, ()):
            if q in valid or q in s.rows or q in s.bad or s.D % q == 0:
                continue
            valid.add(q)
            own[q] = z
            stack.append(q)
    t0 = time.time()
    ref = C.Forest(s, roots, sorted(own.items()), head).lower()[0]
    t1 = time.time()
    ff = FastForest(s, roots, sorted(own.items()), head)
    got = ff.lower()[0]
    t2 = time.time()
    print('transplant f', f, 'head', head, 'match', ref == got,
          'ref10', len(str(ref)) - 1, 'fast10', len(str(got)) - 1,
          'ref %.2fs fast %.2fs' % (t1 - t0, t2 - t1), flush=True)
    assert ref == got


if __name__ == '__main__':
    for tag in ('orbit48root34c', 'orbit48root34e'):
        check_packet(tag)
    check_packet('orbit48root34f', head=40)
    for head in (8, 16, 32):
        check_transplant(78, head)
