"""Generate certificates in optional FLINT; cold checking is separate."""
import argparse
import gzip
import json
import sys

from VerifyEuler import HERE, parameters, verify_record
from Discover import admissible_window, lll_proof
from Verify import sides, verify_window


def discover(key, i, j, max_h):
    n, s, r = parameters(key, i, j)
    packet = dict(key=key, i=i, j=j, sides=[])
    for side, (r_side, lo, end) in enumerate(sides(n, s, r)):
        windows = []
        packet['sides'].append(windows)
        while lo <= end:
            hi, h, u = admissible_window(n, s, r_side, lo, end, max_h)
            proof = 'direct' if not h else lll_proof(n, s, r_side, lo, hi, h, u)
            if proof is None:
                raise ValueError(f'no short polynomial for {key} {i} {j}')
            if verify_window(n, s, r_side, lo, hi, proof):
                raise ValueError(f'genuine divisor for {key} {i} {j}')
            windows.append([hi, proof])
            lo = hi + 1
            if len(windows) >= 128:
                raise ValueError(f'unfinished {key} {i} {j}')
        print(key, i, j, 'side', side, 'windows', len(windows), flush=True)
    verify_record(packet)
    return packet


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases', nargs='+', help='BLOCK@I@J, e.g. 31,268:C@20@22')
    p.add_argument('--max-h', type=int, choices=range(3, 65), default=12)
    p.add_argument('--output', type=str, default=HERE / 'Certificate.json.gz')
    args = p.parse_args()
    recs = [discover(key, int(i), int(j), args.max_h) for key, i, j in
            (case.rsplit('@', 2) for case in args.cases)]
    raw = json.dumps(dict(version=1, records=recs), separators=(',', ':')).encode('ascii') + b'\n'
    with open(args.output, 'wb') as f:
        f.write(gzip.compress(raw, compresslevel=9, mtime=0))


if __name__ == '__main__':
    main()
