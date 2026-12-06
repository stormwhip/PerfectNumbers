"""Compose the whole fixed-Euler (18,1), v3=18, v5=6 leaf offline."""
import argparse
import json
from pathlib import Path
import sys

H = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H / 'Continuation' / 'Lead'))
from R6SixLocal import check as local
from R6SixSplit import run as outer
from R6SixSquare import run as inner

S = [18, 1, 3, 18, 5, 6]
Q, R = 19531, 127159831
OUTER = [4, 8, 14, 18, 22, -24, 26, 28, 36]
INNER = [2, 4, 12, 14]


def check():
    assert __debug__
    z = local()
    assert z['scope'] == S and (z['q'], z['nested_square']) == (Q, R)
    cuts = [(q, e) for q, e, _, _ in z['cuts']]
    assert len(cuts) == len(set(cuts)) and all(q in (Q, R) for q, _ in cuts)
    # The actual Euler prime is fixed; all other positive exponents are even.
    # Both axes are compulsory by the authenticated sigma divisibilities in local().
    a = outer(OUTER)
    b = inner(INNER)
    for result, owner, scope, finite, tail, nested in [
        (a, Q, S, [abs(e) for e in OUTER[:-1]], 36, [2]),
        (b, R, S + [Q, 2], INNER[:-1], 14, []),
    ]:
        assert result['scope'] == scope and result['owner'] == owner
        assert [(row['height'], row['tail']) for row in result['rows']] == [(e, False) for e in finite] + [(tail, True)]
        covered = finite + nested + [e for q, e in cuts if q == owner]
        assert sorted(covered) == list(range(2, tail, 2))
        assert all(row['result']['v5'] == 6 and row['result']['closed'] for row in result['rows'])
    return dict(scope=S, closed=True, local=z, outer=a, square=b)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.parse_args()
    print(json.dumps(check(), sort_keys=True), flush=True)
