"""Optional discovery using python-flint; the cold verifier does not import FLINT."""
import argparse
import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if (HERE / '.deps').is_dir():
    sys.path.insert(0, str(HERE / '.deps'))
from flint import fmpz, fmpz_mat
from Verify import (case, row_polynomials, sides, verify_record, verify_window,
                    window_parameters)


def admissible_window(n, s, r, lo, hi, max_h):
    """Use a conservative LLL determinant bound to propose a long prefix."""
    D = s * lo + r
    best_end, best_h, best_u = min(hi, lo + 15), 0, 0
    for h in range(3, max_h + 1):
        T = h * (h - 1) // 2
        margin = (h * 2 ** ((h + 2) // 4)) ** h
        Dh = D ** h
        numerator, denominator = 1, margin
        factor = 1
        for u in range(1, h):
            numerator *= Dh
            factor *= n
            denominator *= factor
            target = (numerator - 1) // denominator
            needed = max(1, (best_end - lo + 2) // 2)
            if target < needed ** T:
                continue
            X = int(fmpz(target).root(T))
            end = min(hi, lo + 2 * X)
            if end > best_end:
                best_end, best_h, best_u = end, h, u
                if end == hi:
                    return best_end, best_h, best_u
    return best_end, best_h, best_u


def lll_proof(n, s, r, lo, hi, h, u):
    _, X, D, c = window_parameters(n, s, r, lo, hi)
    rows = row_polynomials(n, c, h, u)
    scales = [X ** j for j in range(h)]
    basis = [[v * scales[j] for j, v in enumerate(row)] + [0] * (h - len(row)) for row in rows]
    short = fmpz_mat(basis).lll()
    cutoff = D ** u
    good = [(sum(abs(short[i, j]) for j in range(h)), i) for i in range(h)]
    good = sorted((norm, i) for norm, i in good if 0 < norm < cutoff)
    if not good:
        return None
    polys = []
    for _, i in good[:1]:
        poly = []
        for j, scale in enumerate(scales):
            a, rem = divmod(int(short[i, j]), scale)
            if rem:
                raise ValueError('nonintegral coefficient after undoing column scaling')
            poly.append(a)
        polys.append(poly)
    return [h, u, polys]


def discover(name, depth, max_h):
    n, s, residues = case(name, depth)
    if not (n < s ** 4 and s ** 3 < n):
        raise ValueError('not a strictly quartic-to-cubic pilot')
    record = dict(case=name, depth=depth, classes=[])
    for class_no, r in enumerate(residues):
        claims = []
        record['classes'].append(claims)
        for side_no, (residue, lo, end) in enumerate(sides(n, s, r)):
            windows = []
            claims.append(windows)
            while lo <= end:
                hi, h, u = admissible_window(n, s, residue, lo, end, max_h)
                proof = 'direct' if h == 0 else lll_proof(n, s, residue, lo, hi, h, u)
                if proof is None:
                    raise ValueError(f'LLL did not meet shortness test: {name} {depth} '
                                     f'class {class_no}, side {side_no}, window {len(windows)}')
                found = verify_window(n, s, residue, lo, hi, proof)
                if found:
                    d = found[0] if side_no == 0 else n // found[0]
                    raise ValueError(f'genuine divisor {d}')
                windows.append([hi, proof])
                lo = hi + 1
                if len(windows) > 128:
                    raise ValueError('discovery window limit exceeded; no certificate')
            print(f'{name} depth {depth}, CRT class {class_no}, side {side_no}: {len(windows)} windows',
                  flush=True)
    verify_record(record)
    return record


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('cases', nargs='+', help='each canonical name with depth, e.g. 31,268:C@33')
    p.add_argument('--max-h', type=int, default=12)
    p.add_argument('--output', type=Path, default=HERE / 'Certificate.json.gz')
    args = p.parse_args()
    if not 3 <= args.max_h <= 64:
        p.error('--max-h must be between 3 and 64')
    records = [discover(name, int(depth), args.max_h) for name, depth in
               (item.rsplit('@', 1) for item in args.cases)]
    raw = json.dumps(dict(version=2, records=records), separators=(',', ':')).encode('ascii') + b'\n'
    args.output.write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))


if __name__ == '__main__':
    main()
