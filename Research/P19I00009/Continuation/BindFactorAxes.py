"""Attach replayed compulsory prime axes to their exact open parents."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from Verify import command, subtract


HERE = Path(__file__).resolve().parent
PROOF = 'Continuation/F/FactorAxes.py'
CASES = ('h26_six', 'h26_eight', 'h26_eighteen', 'h28', 'h28_square', 'h28_double_square', 'h28_fourth')


def replay(workers):
    def check(case):
        return command(HERE / 'F/FactorAxes.py', case)

    with ThreadPoolExecutor(max_workers=min(workers, len(CASES))) as pool:
        return dict(zip(CASES, pool.map(check, CASES)))


def bind(parent, receipt, scope):
    assert receipt['scope'] == scope
    split = receipt['split']
    closed = receipt['excluded']
    remaining = sorted(subtract(set(split['spectrum']), closed))
    assert remaining == receipt['remaining']
    assert split['first_unaffordable'] > max(split['spectrum'])
    assert [leaf['scope'] for leaf in receipt['leaves']] == [scope + [split['owner'], e] for e in closed]
    assert all(leaf['closed'] for leaf in receipt['leaves'])
    key = f'owner={scope[-1]}'
    assert key not in parent
    parent[key] = dict(coordinate='forced_owner_exponent', scope=scope, owner=str(split['owner']),
                       closed=closed, open=remaining, tail=split['first_unaffordable'], proof=PROOF)


def apply(results, frontier, receipts):
    assert results['key'] == frontier['key'] == [19, 30]
    assert results['status'] == frontier['status'] == 'OPEN'
    h26 = frontier['refined_cells']['12,26']
    for exponent, case in [(6, 'h26_six'), (8, 'h26_eight'), (18, 'h26_eighteen')]:
        assert exponent in h26['open']
        bind(h26, receipts[case], [12, 26, int(h26['owner']), exponent])

    h28 = frontier['refined_cells']['12,28']
    first = h28['owner=1']
    assert 1 in h28['open'] and 2 in first['open']
    scope = [12, 28, int(h28['owner']), 1, int(first['owner']), 2]
    bind(first, receipts['h28'], scope)
    second = first['owner=2']
    assert 2 in second['open']
    square_scope = scope + [int(second['owner']), 2]
    bind(second, receipts['h28_square'], square_scope)
    square = second['owner=2']
    assert square['open'] == [2] and not receipts['h28_double_square']['remaining']
    bind(square, receipts['h28_double_square'], square_scope + [int(square['owner']), 2])
    square['open'] = []
    square['closed'] = sorted(square['closed'] + [2])
    second['open'] = sorted(subtract(set(second['open']), [2]))
    second['closed'] = sorted(second['closed'] + [2])
    assert second['open'] == [4] and not receipts['h28_fourth']['remaining']
    bind(second, receipts['h28_fourth'], scope + [int(second['owner']), 4])
    second['open'] = []
    second['closed'] = sorted(second['closed'] + [4])
    first['open'] = sorted(subtract(set(first['open']), [2]))
    first['closed'] = sorted(first['closed'] + [2])
    return results, frontier
