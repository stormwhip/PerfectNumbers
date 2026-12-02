"""Cold exact donor-row output; does not assert exponents in N or close any leaf."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'ProofTreeV22'))
from BigPrime import prime64

U = 51097710359200447
A = 7493058461881
C = 3746802582418798429


def check():
    if not all(prime64(p) for p in (U, 3, 31, A, C)):
        raise ValueError('not a certified 64-bit prime')
    if U*U+U+1 != 3*31*A*C or len({U, 3, 31, A, C}) != 5:
        raise ValueError('incorrect complete factorization')
    return (U, (3, 31, A, C))


if __name__ == '__main__':
    print(check())
