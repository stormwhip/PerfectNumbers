"""Check the committed mathematical PB/SAT toy; optionally replay its LRATs."""
import argparse
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent


def base_rows():
    # a := v_5 = 2, b := v_3 >= 2, c := v_11 >= 2, d := v_31 >= 2.
    # For odd perfect N, sigma(5^2)=31 divides 2N if a holds; 31=3 mod 4
    # cannot be the unique odd-exponent (Euler) prime. Thus a implies d.
    if not (1 + 5 + 5**2 == 31 and 31 % 4 == 3):
        raise ValueError('bad sigma/Euler premise')
    # Exact multiplicative abundancy contradicts the four simultaneous bounds,
    # using monotonicity of sigma(p^e)/p^e at each of these fixed primes.
    ratio = prod(Fraction(1 + p + p*p, p*p) for p in (3, 5, 11, 31))
    if not (ratio == Fraction(572299, 281325) and ratio > 2):
        raise ValueError('bad abundance premise')
    # x/y are abstract key selectors. x=>c and y=>c are stipulated semantics
    # of the illustrative keys, not results about any real frontier key.
    return [(-1, 4), (-1, -2, -3, -4), (-5, 3), (-6, 3)]


CASES = {
    'base': ((), 26),
    'donor': ((1, 2, 5), 0),
    'target': ((1, 2, 6), 0),
    'guard': ((1, 2, 3), 0),
    'unsafe': ((1, 2), 1),
    'no11': ((1, 2, -3), 1),
}
ARCHIVED = ('donor', 'target', 'guard', 'unsafe')


def encode(rows):
    text = f'p cnf 6 {len(rows)}\n'
    text += ''.join(' '.join(map(str, c)) + ' 0\n' for c in rows)
    return text.encode('ascii')


def replay(checker, formula, proof, expected):
    proc = subprocess.run([checker, str(HERE / (formula + '.cnf')),
                           str(HERE / (proof + '.lrat'))],
                          text=True, capture_output=True, timeout=30)
    verified = 's VERIFIED' in proc.stdout.splitlines()
    if proc.returncode != expected or verified != (expected == 20):
        raise RuntimeError(f'{formula}/{proof}: {proc.returncode}\n'
                           f'{proc.stdout}\n{proc.stderr}')
    print(f'{formula}/{proof}: lrat-trim exit {expected}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checker', help='path to CaDiCaL tree test/cnf/lrat-trim')
    args = parser.parse_args()
    for name, (units, expected) in CASES.items():
        rows = base_rows() + [(lit,) for lit in units]
        if name in ARCHIVED and (HERE / (name + '.cnf')).read_bytes() != encode(rows):
            raise ValueError(f'{name}: committed formula differs from semantic encoding')
        models = [t for t in product((0, 1), repeat=6)
                  if all(any(t[abs(lit)-1] == (lit > 0) for lit in c) for c in rows)]
        if len(models) != expected:
            raise ValueError(f'{name}: expected {expected} models, got {len(models)}')
        print(f'{name}: {len(models)} models; first {models[0] if models else None}')
    if args.checker:
        for name in ('donor', 'target', 'guard'):
            replay(args.checker, name, name, 20)
        replay(args.checker, 'unsafe', 'guard', 1)


if __name__ == '__main__':
    main()
