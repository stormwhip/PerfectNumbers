"""Project explicit Euler exclusions against the frozen 2/7 baseline only."""
import argparse
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from VerifyEuler import HERE, parameters, require, verify_record


def baseline_c(n, i, j):
    return i >= 64 or j >= 28 or (412 * 31 ** i * 3229 ** j) ** 7 > n ** 2


def main():
    sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packet', nargs='*', default=[HERE / 'Certificate.json.gz'],
                        help='receipts to cold-verify then project')
    args = parser.parse_args()
    den_c = (3229 ** 103 - 1) // 3228
    after = {'31,268:C': set(), '13,612:Z': set()}
    early = {key: set() for key in after}
    cube = {key: set() for key in after}
    for path in args.packet:
        with gzip.open(path, 'rt', encoding='ascii') as f:
            records = json.load(f)['records']
        for record in records:
            key, lo_i, lo_j, _ = verify_record(record)
            n, s, _ = parameters(key, lo_i, lo_j)
            require(s ** 3 < n, 'not below cube')
            if key == '31,268:C':
                cells = {(i, j) for i in range(lo_i, 269) for j in range(lo_j, 102)}
                old = {(i, j) for i, j in cells if baseline_c(den_c, i, j)}
                # Earlier Euclidean subcube test used 10^7 s^3 > C.
                early[key].update((i, j) for i, j in cells
                                  if j < 28 and 10 ** 7 * (412 * 31 ** i * 3229 ** j) ** 3 <= n)
                cube[key].update((i, j) for i, j in cells
                                 if j < 28 and (412 * 31 ** i * 3229 ** j) ** 3 <= n)
            else:
                cells = {(0, j) for j in range(lo_j, 613)}
                old = {(i, j) for i, j in cells if j >= 176}
                early[key].update((i, j) for i, j in cells if j < 176)
                cube[key].update((i, j) for i, j in cells if (2452 * 13 ** j) ** 3 <= n)
            after[key].update(cells - old)
    new_c = after['31,268:C']
    # Even the largest window enumerated in the Dec02 source used a half-index
    # cap < 3e8 at 10^583 to define its coordinate band. These are much lower m.
    require(all((2 + 4 * 300_000_000) * 31 ** i * 3229 ** j < 10 ** 580
                for i, j in new_c), 'overlap with Dec02 upper multiplier bands')
    require(all(i > 0 and j > 0 for i, j in new_c), 'V22 q+1-origin overlap')
    for key in after:
        print(f'{key}: {len(after[key])} unique new position coordinates vs stated strongest blanket baseline; '
              f'{len(early[key])} vs stated earlier comparison; {len(cube[key])} below the cube cutoff')
    print('Position counts do not imply unconditional full-coordinate exclusions.')


if __name__ == '__main__':
    main()
