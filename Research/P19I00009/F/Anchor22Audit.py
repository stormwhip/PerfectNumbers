"""Independent no-local-ban exact-price audit of the two anchor22/x16 late branches."""
from functools import cache
from pathlib import Path
import json
import runpy
import sys

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
from Check import A, BASE, R19, S, T, vp

ROOT = {19: 30, T: 2, S: 6, A: 22, 47: 16}
Q = 7550870927
CHILD = {4: 104864017600528002846806915272735069951,
         6: 118486867889627969568677}
HINTS = {4: (2127357527, 3701498424763, 15458581753597, 43195983185686618024521855603329410674610736527),
         6: (2127357527, 1128264012919, 47808302772288912637351, 13603501, 5278383289,
             15039918065941192283888082751)}


def check():
    assert __debug__
    stock = runpy.run_path(str(R19 / 'Paired/Leaves.py'))['registry']()
    sys.path.insert(0, str(R19 / 'LeadCells'))
    from BigPrime import PrimeRegistry
    import ExactState
    sys.path.insert(0, str(R19.parent / 'PairedAudit'))
    import Many
    table = json.loads((H / 'Anchor22Registry.json').read_bytes())
    assert table['schema'] == 'V22ECPP1'
    pool = table['ecpp']
    chains = PrimeRegistry(pool)
    used = set()

    @cache
    def reg(r):
        k = str(r)
        if k in pool:
            assert chains(r)
            used.add(k)
            return True
        return stock(r)

    registered = ExactState.O.owner_registry
    ExactState.O.owner_registry = lambda: reg
    try:
        assert {4, 6} <= set(ExactState.split(ROOT, Q))
        detail = {}
        for e, p in CHILD.items():
            parent = ROOT | {Q: e}
            record = {}
            for h in ExactState.split(parent, p):
                rows = parent | {p: h}
                X, out, D = ExactState.state(rows)
                targets = tuple(r for r in rows if r > (BASE//X).bit_length()+1 and rows[r] > vp(out, r))
                hints = tuple(r for r in HINTS[e] if D % r == 0)
                assert all(reg(r) for r in (*rows, *hints))
                record[h] = Many.check(22, 47, 16, targets, hints, override=rows)
            assert record
            detail[e] = record
    finally:
        ExactState.O.owner_registry = registered
    assert used == set(pool)
    return {'scope': [2, 6, 22, 47, 16], 'closed_Q_heights': [4, 6],
            'Q': Q, 'floors_by_subheight': detail}


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
