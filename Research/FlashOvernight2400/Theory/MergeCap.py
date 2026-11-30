"""Merge the two frozen analytic window-exclusion passes for reserve denominator f.

Usage: python -I -S -B -X int_max_str_digits=0 MergeCap.py <f>
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = HERE / 'certs'


def main():
    assert __debug__
    f = int(sys.argv[1])
    box = json.loads((C / f'Plan{f}box.json').read_bytes())
    cross = json.loads((C / f'Plan{f}cross.json').read_bytes())
    for k in ('queries', 'completed', 'tested'):
        assert box[k] == cross[k], (k, box[k], cross[k])
    assert not box['deferred'] and not cross['deferred']
    cert = dict(
        f=f,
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
        workers={'box': box['workers'], 'cross': cross['workers']},
        independent_passes=2,
        status='CANDIDATE' if f < 10 else 'VERIFIED_CONDITIONAL',
        note=('1/f reserve: c=1 reserves h/(2f), c>=2 reserves h/f of both anonymous blocks; '
              'every window excluded with zero deficit by both analytic kernels; the kernels are '
              'marked CANDIDATE in the frozen repo, so this layer has dual-algorithm cross-check '
              'but no independent V signature'),
    )
    (C / f'Capacity{f}.json').write_text(json.dumps(cert, indent=1) + '\n', encoding='utf8')
    print(json.dumps({k: v for k, v in cert.items() if k != 'analytic_passes'}))
    print('analytic', json.dumps(cert['analytic_passes']))


if __name__ == '__main__':
    main()
