"""Apply the complete (12,22) cover to the exact continuation frontier."""

import json
from pathlib import Path

from Advance import whole
from Verify import command


HERE = Path(__file__).resolve().parent


def replay():
    proof = HERE / 'F/Close22.py'
    receipt = command(proof, '--check', lines=True)[-1]
    assert receipt == json.loads(proof.with_name('Close22Receipt.json').read_bytes())
    return receipt


def apply(results, frontier, receipt):
    assert results['key'] == frontier['key'] == [19, 30]
    assert results['status'] == frontier['status'] == 'OPEN'
    cell = frontier['refined_cells']['12,22']
    assert receipt['scope'] == [12, 22] and receipt['closed'] and receipt['whole_closed']
    assert receipt['primary']['owner'] == int(cell['owner'])
    assert receipt['upper_closed'] == cell['closed'] == [6, 8, 10]
    assert cell['open'] == [2, 4] and not receipt['remaining']
    assert receipt['primary']['spectrum'] == sorted(cell['open'] + cell['closed'])
    leaves = receipt['leaves']
    assert len(leaves) == receipt['leaf_count'] == 44
    assert {leaf['scope'][3] for leaf in leaves} == set(cell['open'])
    assert all(leaf['scope'][:3] == [12, 22, int(cell['owner'])] and leaf['closed'] for leaf in leaves)
    whole(results, frontier, [12, 22], 'Continuation/CloseTwentyTwo.py')
    return results, frontier
