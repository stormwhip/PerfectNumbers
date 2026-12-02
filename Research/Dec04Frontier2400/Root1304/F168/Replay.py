"""Exact split and two checked new leaves at (13,4):168."""
import json
import runpy
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
PARENT = runpy.run_path(str(HERE.parent / 'Replay.py'))
V = PARENT['Verify']
PIVOT = 587062252516880486410662191647


def replay():
    assert __debug__
    sys.set_int_max_str_digits(0)
    parent_receipt = json.loads((HERE.parent / 'Receipt.jsonl').read_bytes().splitlines()[-1])
    domain, _ = PARENT['domain'](30941)
    _, prior = PARENT['history'](domain)
    assert 168 in prior and 168 in parent_receipt['open']
    seed = PARENT['seed'](30941, 168)
    B, parent = V._seed(seed)
    a = V._arithmetic(parent)
    reg = PARENT['load_registry'](HERE / 'Registry.json')
    assert reg(PIVOT)
    assert V._vp(a.d, PIVOT)[0] == 1
    assert (30941**13 - 1) // (30941 - 1) % PIVOT == 0 and 169 % 13 == 0
    assert PIVOT % 4 == 3
    assert a.x*a.d*PIVOT**29 <= B < a.x*a.d*PIVOT**30  # one copy is prepaid in a.d
    rows = list(V._split(parent, a, PIVOT, B))
    assert [dict(r.exact)[PIVOT] for r in rows] == list(range(2, 31, 2))
    checks, direct, remaining = [], [], []
    for row in rows:
        e = dict(row.exact)[PIVOT]
        state = V._arithmetic(row)
        if state.conflict or state.x*state.d > B or state.sigma > 2*state.x:
            direct.append(e)
        elif e in (10, 12):
            certificate = (HERE / f'E{e}.v22').read_text(encoding='ascii')
            result = V.verify_summary(seed+f'exact {PIVOT} {e}\n',certificate,registry=reg,collect_open=False)
            assert result.proved and not result.open_leaves and result.operators == {'cyclo-return':1}
            checks.append(e)
        else:
            remaining.append(e)
    assert len(direct)==12 and checks==[10,12] and remaining==[6]
    return {'key':[13,4],'first':168,'pivot':PIVOT,'strict_even_tail':32,
            'direct':direct,'stock_verified':checks,'remaining':remaining,'whole_first_closed':False}


if __name__ == '__main__':
    out = replay()
    assert out == json.loads((HERE / 'Receipt.json').read_bytes())
    print(json.dumps(out,sort_keys=True))
