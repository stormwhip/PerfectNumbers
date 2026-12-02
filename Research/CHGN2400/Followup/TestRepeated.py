"""Cold tamper checks for multiplicity-two window proof."""
import copy
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from VerifyRepeated import HERE, require, verify_record


def rejects(record, expected):
    try:
        verify_record(record)
    except ValueError as error:
        require(expected in str(error), str(error))
    else:
        raise ValueError(f'malformed record passed: {expected}')


def main():
    sys.set_int_max_str_digits(0)
    with gzip.open(HERE/'Repeated.json.gz','rt',encoding='ascii') as f:
        rec = json.load(f)
    require(rec['version'] == 1 and rec['depth'] == 90, 'wrong bundled scope')
    verify_record(rec)
    x = copy.deepcopy(rec)
    x['classes'].pop()
    rejects(x, 'missing residue class')
    x = copy.deepcopy(rec)
    x['classes'][0].pop()
    rejects(x, 'incomplete interval')
    x = copy.deepcopy(rec)
    x['classes'][0].insert(1,x['classes'][0][0])
    rejects(x, 'bad endpoint or overlap')
    x = copy.deepcopy(rec)
    w = next(y for group in x['classes'] for y in group if y[1] != 'direct')
    w[1][2][0] += 1
    rejects(x, 'not in the integer row lattice')
    x = copy.deepcopy(rec)
    w = next(y for group in x['classes'] for y in group if y[1] != 'direct')
    w[1][2] = [0]*w[1][0]
    rejects(x, 'strict size inequality')
    x = copy.deepcopy(rec)
    x['depth'] = 125
    rejects(x, 'no improvement')
    print('PASS repeated-divisor coverage, lattice, strict shortness and scope tamper tests')


if __name__ == '__main__':
    main()
