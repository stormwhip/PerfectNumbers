"""Chunked frozen replay of a Reserved438x12-root34 packet (audit support, task-27).

The frozen Verify34Forest.replay aborts the whole packet on external process kill; this driver
reuses the same frozen functions (child_domain, C.Forest, exact_absence_bound, PrimeCheck) but
replays a requested subset of record exponents so long packets can be replayed in pieces.
Run: python -I -S -B -X int_max_str_digits=0 replay_34_chunk.py <packetfile> <f1,f2,...>
"""
import gzip
import json
import sys
from functools import cache
from hashlib import sha256
from math import prod
from pathlib import Path

H = Path(__file__).resolve().parents[1]/'Propagation'
sys.path[:0] = [str(H), str(H.parent/'Seven'), str(H.parents[1]/'RootFiveNext'),
                str(H.parents[1]/'Session20261126'), str(H.parents[1]/'Night2400/A')]
import Verify34Forest as F
from Verify34Forest import child_domain, exact_state, C, B, prime64, level, P, q
from MaskedForest import exact_absence_bound


def main():
    path = Path(sys.argv[1])
    want = {int(x) for x in sys.argv[2].split(',')} if len(sys.argv) > 2 else None
    cases, tail = child_domain(P, (19,), q)
    raw = path.read_bytes()
    obj = json.loads(gzip.decompress(raw))
    assert set(obj) == {'records', 'ecpp'}
    cert = obj['ecpp']
    reached = set()
    done = []
    weakest = None

    @cache
    def prime(p):
        if p < 2**64:
            return prime64(p)
        x = p
        k = str(p)
        reached.add(k)
        for row in cert[k]:
            assert x == row[0]
            x = level(*row)
        return prime64(x)

    for z in obj['records']:
        rows = list(map(tuple, z['P']))
        f = rows[1][1]
        if want is not None and f not in want:
            continue
        assert set(z) == {'P', 'bad', 'tree', 'unresolved'} and not z['unresolved'] and z['bad'] == [19]
        assert len(rows) == 2 and rows[0] == P[0] and rows[1][0] == q
        assert rows == cases[str(f)] and f not in done
        done.append(f)
        s = C.State(rows)
        ok, X, D, n = exact_state(rows, (19,))
        assert ok and not s.conflict and (s.X, s.D) == (X, D)
        t = z['tree']
        assert set(t) == {'type', 'roots', 'owners', 'head'} and t['type'] == 'forest'
        roots, edges, head = (t[k] for k in ('roots', 'owners', 'head'))
        C.validate_forest(s, roots, edges, head, prime)
        u = C.Forest(s, roots, edges, head).lower()[0]
        v = exact_absence_bound(rows, roots, edges, head, (19,), B)
        value = min(u, v)
        assert value > B
        weakest = value if weakest is None else min(weakest, value)
        print('PASS first', f, 'roots/owners', len(roots), len(edges),
              'floor', len(str(value))-1, flush=True)
    print('CHUNK', sorted(done), 'n=', len(done), 'tail', tail,
          'ecpp_reached', len(reached), 'weakest_floor', len(str(weakest))-1,
          'sha256', sha256(raw).hexdigest(), flush=True)
    assert set(reached) <= set(cert)


if __name__ == '__main__':
    main()
