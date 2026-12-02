"""Discover multiplicity-two CHGN witnesses; FLINT is optional for replay."""
import argparse
import gzip
import json
import sys
from pathlib import Path

from VerifyRepeated import HERE, N, progression, rows, verify_record, verify_window
from Discover import fmpz, fmpz_mat
from Verify import ceildiv, window_parameters
from math import isqrt


def widest(s, r, lo, hi, cap):
    D = s*lo+r
    best = min(hi, lo+15), 0, 0
    for h in range(3, cap+1):
        T = h*(h-1)//2
        margin = (h * 2 ** ((h+2)//4))**h
        for u in range(1, (h+1)//2):
            bound = (D ** (2*u*h) - 1) // (margin * N ** (u*(u+1)))
            target = max(1, (best[0]-lo+2)//2)
            if bound < target**T:
                continue
            last = min(hi, lo+2*int(fmpz(bound).root(T)))
            if last > best[0]:
                best = last, h, u
                if last == hi:
                    return best
    return best


def lll(s, r, lo, hi, h, u):
    _, W, D, c = window_parameters(N, s, r, lo, hi)
    scales = [W**i for i in range(h)]
    mat = [[v*scales[j] for j, v in enumerate(row)] + [0]*(h-len(row)) for row in rows(c, h, u)]
    ls = fmpz_mat(mat).lll()
    prior = min((sum(abs(ls[i,j]) for j in range(h)), i) for i in range(h))
    if not 0 < prior[0] < D**(2*u):
        raise ValueError('no short vector')
    a = []
    for j, scale in enumerate(scales):
        value, rem = divmod(int(ls[prior[1], j]), scale)
        if rem:
            raise ValueError('nonintegral rescaling')
        a.append(value)
    return [h, u, a]


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('depth', type=int)
    p.add_argument('--max-h', type=int, choices=range(3,65), default=12)
    p.add_argument('--output', type=Path, default=HERE/'Repeated.json.gz')
    a = p.parse_args()
    s, residues = progression(a.depth)
    doc = dict(version=1, depth=a.depth, classes=[])
    for i, r in enumerate(residues):
        entries = []
        doc['classes'].append(entries)
        lo, end = ceildiv(2-r,s), (isqrt(N)-r)//s
        while lo <= end:
            hi, h, u = widest(s, r, lo, end, a.max_h)
            proof = lll(s,r,lo,hi,h,u) if h else 'direct'
            if not verify_window(s,r,lo,hi,proof):
                raise ValueError('genuine square divisor discovered')
            entries.append([hi,proof])
            lo = hi+1
            if len(entries) > 128:
                raise ValueError('window budget exhausted')
        print(f'class {i}: {len(entries)} windows',flush=True)
    verify_record(doc)
    raw = json.dumps(doc,separators=(',',':')).encode('ascii') + b'\n'
    a.output.write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))


if __name__ == '__main__':
    main()
