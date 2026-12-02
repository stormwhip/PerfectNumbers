"""Cold CHGN certificate for squared divisors of Phi_619(13)."""
import gzip
import json
import sys
from math import comb, gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from Verify import (ceildiv, in_lattice, integer, integer_residues, integer_roots,
                    require, window_parameters)

P, E, ELL = 13, 618, 619
X = P ** E
N = (P * X - 1) // 12
STEP = 2 * ELL


def progression(b):
    require(type(b) is int and 1 <= b < 125, 'no improvement on historical exponent 125')
    require(all(ELL % d for d in range(2, 1 + isqrt(ELL))) and P % ELL != 1,
            'prime index prerequisite')
    m = P ** b
    s = STEP * m
    residues = sorted(r + m * ((1 - r) * pow(m, -1, STEP) % STEP)
                      for r in integer_residues(P, b))
    require(gcd(N, s) == 1 and all(gcd(r, s) == 1 for r in residues), 'nonunit residue')
    return s, residues


def rows(c, h, u):
    require(type(h) is int and type(u) is int and 1 <= u and 2 * u < h <= 64,
            'bad multiplicity-two lattice dimension')
    out = []
    for j in range(h):
        k = min(j, 2*u)
        out.append([0] * (j-k) + [N ** (u-k//2) * comb(k, i) * c ** (k-i)
                                    for i in range(k + 1)])
    return out


def verify_window(s, r, lo, hi, proof):
    if proof == 'direct':
        require(0 <= hi - lo < 16, 'invalid direct window')
        return all(N % (s*x+r)**2 for x in range(lo, hi + 1))
    require(isinstance(proof, list) and len(proof) == 3, 'bad window proof')
    h, u, a = proof
    mid, W, D, c = window_parameters(N, s, r, lo, hi)
    in_lattice(rows(c, h, u), a)
    size = sum(abs(t) * W ** k for k, t in enumerate(a))
    require(0 < size < D ** (2*u), 'strict size inequality')
    return all(N % (s*(mid+w)+r)**2 for w in integer_roots(a, lo-mid, hi-mid))


def verify_record(rec):
    b = rec['depth']
    s, residues = progression(b)
    classes = rec['classes']
    require(isinstance(classes, list) and len(classes) == 2, 'missing residue class')
    for r, claims in zip(residues, classes):
        start, end = ceildiv(2-r, s), (isqrt(N)-r)//s
        lo = start
        require(isinstance(claims, list), 'invalid class record')
        for item in claims:
            require(isinstance(item, list) and len(item) == 2, 'invalid window record')
            hi, proof = item
            require(lo <= integer(hi) <= end, 'bad endpoint or overlap')
            require(verify_window(s, r, lo, hi, proof), 'genuine squared divisor')
            lo = hi + 1
        require(lo == max(start, end+1), 'incomplete interval')
    return b, sum(map(len, classes))


def main():
    sys.set_int_max_str_digits(0)
    require(len(sys.argv) <= 2, 'usage: VerifyRepeated.py [archive]')
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / 'Repeated.json.gz'
    with gzip.open(path, 'rt', encoding='ascii') as f:
        doc = json.load(f)
    require(doc['version'] == 1, 'unknown certificate version')
    b, count = verify_record(doc)
    print(f'PASS (13,618) depth >= {b} forces v_r(Z) <= 1; {count} complete windows')


if __name__ == '__main__':
    main()
