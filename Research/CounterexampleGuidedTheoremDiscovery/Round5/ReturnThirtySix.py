"""Cold return-price transfer to the remaining canonical (7,24):36 axis."""
import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'Round4'))
from LowSeven import C, Q, child_domain, over_two, returned, sig
from JoinSeven import invoke

F = 36
P = 74567947633


def abundance_thirty():
    p = 1777067600152865011
    pre = [(7,24), (Q,30)]
    assert C.pc.prime64(p) and sig(Q,30) % p == 0
    ds, tail = child_domain(pre, (19,), p)
    assert '14' in ds and sig(p,14) % 15 == 0
    assert over_two([(7,24), (3,2), (5,1)]) and 3 % 4 == 3
    return {'first': 30, 'pivot': p, 'domain': list(map(int,ds)), 'tail': tail,
            'closed': [14], 'open': [int(g) for g in ds if g != '14']}


def replay():
    if not __debug__:
        raise ValueError('do not use -O')
    rows = [(7, 24), (Q, F)]
    assert C.pc.prime64(P) and sig(Q, F) % P == 0
    assert over_two([(7,24), (3,2), (5,1)]) and 3 % 4 == 3
    ds, tail = child_domain(rows, (19,), P)
    closed = {}
    for g, exact in ds.items():
        incoming = prod(sig(q,h) for q,h in exact)
        bans = (19,5) if incoming % 3 == 0 else (19,3) if incoming % 5 == 0 else (19,)
        result = returned(exact, Q, bans, True)
        if result['closed']:
            assert int(g) % 2 == 1 and result['input_floor'] >= 2400
            closed[g] = {'bans': bans, **result}
    proof = invoke(HERE.parent/'Round3'/'SevenReplay.py', HERE.parent/'Round4'/'CompulsoryF36.json')
    node = proof['proof']
    assert proof['first'] == F and (node['pivot'], node['domain'], node['tail']) == (P, list(map(int,ds)), tail)
    return {'key': [7,24], 'first': F, 'pivot': P, 'domain': list(map(int,ds)), 'tail': tail,
            'closed': sorted(map(int,closed)), 'prices': closed,
            'arithmetic_open': sorted(map(int, ds.keys() - closed.keys())),
            'previous_forest_leaves': sorted(map(int,node['cases'])),
            'new_since_forests': sorted(map(int,closed.keys()-node['cases'].keys())),
            'open_with_forests': sorted(map(int,ds.keys()-closed.keys()-node['cases'].keys())),
            'key_claimed': False, 'shards_claimed': 0}


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--thirty']):
        raise SystemExit('expected --thirty or no arguments')
    print(json.dumps(abundance_thirty() if sys.argv[1:] else replay(), indent=2))
