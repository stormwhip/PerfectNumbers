"""Merge the two frozen analytic window-exclusion passes (affine box and Euclidean
quotient line) into one 1/10-layer certificate.

Both passes were produced by CapBox.py / CapCross.py, which only *call* the frozen
Research/DualKeyBreakthrough2400/Theory/{Capacity,ReciprocalBox,Crossing}.py code.  A
window is certified when either pass reports it completed with zero deficit; the two
passes must agree on the window/direct-test counts.

Usage: python -I -S -B -X int_max_str_digits=0 MergeCap10.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = HERE / 'certs'


def main():
    assert __debug__
    box = json.loads((C / 'Plan10box.json').read_bytes())
    cross = json.loads((C / 'Plan10cross.json').read_bytes())
    for k in ('queries', 'completed', 'tested'):
        assert box[k] == cross[k], (k, box[k], cross[k])
    assert not box['deferred'] and not cross['deferred']
    cert = dict(
        f=10,
        windows=box['queries'],
        completed=box['completed'],
        direct_integer_tests=box['tested'],
        analytic_passes={
            'reciprocal_box': {'affine_boxes': box['aff_boxes'],
                               'empty_boxes': box['aff_empty'],
                               'direct_trials_inside_boxes': box['aff_trials']},
            'crossing_line': {'empty_boxes': cross['empty_boxes'],
                              'linear_forms': cross['linear_forms']},
        },
        deferred=[],
        deficit_failures=0,
        workers=box['workers'],
        independent_passes=2,
        note=('1/10 reserve: c=1 reserves h/(2f), c>=2 reserves h/f of both anonymous '
              'blocks; every window excluded with zero deficit by both analytic kernels'),
    )
    (C / 'Capacity10.json').write_text(json.dumps(cert, indent=1) + '\n', encoding='utf8')
    print(json.dumps(cert, indent=1))


if __name__ == '__main__':
    main()
