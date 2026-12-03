"""Negative controls for the internal Euler extension."""
import copy
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from VerifyEuler import HERE, parameters, require, verify_record


def rejects(func, fragment):
    try:
        func()
    except ValueError as exc:
        require(fragment in str(exc), str(exc))
    else:
        raise ValueError('invalid receipt accepted')


def main():
    sys.set_int_max_str_digits(0)
    rejects(lambda: parameters('31,268:C', 64, 1), 'outside positive-positive')
    rejects(lambda: parameters('31,268:C', 44, 10), 'prior 2/7 frontier')
    rejects(lambda: parameters('13,612:Z', 0, 176), 'prior internal bound')
    for filename in sys.argv[1:] or [HERE / 'Certificate.json.gz']:
        with gzip.open(filename, 'rt', encoding='ascii') as f:
            for rec in json.load(f)['records']:
                verify_record(rec)
                a = copy.deepcopy(rec)
                a['sides'].pop()
                rejects(lambda: verify_record(a), 'missing direct or reciprocal side')
                a = copy.deepcopy(rec)
                a['sides'][1].pop()
                rejects(lambda: verify_record(a), 'coverage gap')
                a = copy.deepcopy(rec)
                claim = next(w for side in a['sides'] for w in side if w[1] != 'direct')
                claim[1][2][0][0] += 1
                rejects(lambda: verify_record(a), 'not in the integer row lattice')
    print('PASS novelty and tamper controls')


if __name__ == '__main__':
    main()
