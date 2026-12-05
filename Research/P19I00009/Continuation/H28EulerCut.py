"""Attach the last fixed-Euler leaf without removing the primary square."""
from pathlib import Path
from Verify import command, subtract

PROOF = 'Continuation/F/H28EulerSix.py'


def apply(results, frontier):
    leaf = command(Path(__file__).resolve().parent.parent / PROOF)
    parent = frontier['refined_cells']['12,28']
    child = parent['owner=1']
    assert parent['open'] == [1, 2] and child['open'] == [6]
    assert leaf['scope'] == [12, 28, int(parent['owner']), 1, int(child['owner']), 6]
    assert leaf['closed'] and leaf['why'] == 'fixed_euler'
    for axis, e in [(child, 6), (parent, 1)]:
        axis['open'] = sorted(subtract(set(axis['open']), [e]))
        assert e not in axis['closed']
        axis['closed'] = sorted(axis['closed'] + [e])
    child['last_leaf_proof'] = PROOF
    return results, frontier
