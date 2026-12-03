"""Cold verifier for internal Euler position certificates (stdlib only)."""
import gzip
import json
import sys
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from Verify import require, sides, verify_class


def parameters(key, i, j):
    require(type(i) is int and type(j) is int and i >= 0 and j >= 0,
            'false valuation lower bounds')
    if key == '31,268:C':
        require(1 <= i < 64 and 1 <= j <= 27, 'outside positive-positive novel domain')
        p, ell = 3229, 103
        M = 31 ** i * 3229 ** j
    elif key == '13,612:Z':
        require(i == 0 and 1 <= j <= 175, 'outside prior internal bound')
        p, ell = 13, 613
        M = 13 ** j
    else:
        raise ValueError('unknown Euler case')
    require(all(ell % t for t in range(2, isqrt(ell) + 1)) and p % ell != 1,
            'cyclotomic prime-order prerequisite failed')
    num, rem = divmod(p ** ell - 1, p - 1)
    require(rem == 0, 'unexpected cyclotomic block')
    mod = 4 * ell * M
    require(gcd(num, mod) == 1 and gcd(4 * ell, M) == 1, 'nonunit class')
    require(mod ** 3 < num < mod ** 4, 'no strict subcubic novelty')
    if key == '31,268:C':
        require(mod ** 7 <= num ** 2, 'anchor covered by prior 2/7 frontier')
    # All internal Euler prime divisors are q=1 mod 4*ell. Positive
    # return lower bounds impose q=-1 mod M; neither claims exact valuations.
    r = 1 + 4 * ell * (-2 * pow(4 * ell, -1, M) % M)
    require(r % M == M - 1 and r % (4 * ell) == 1, 'bad CRT')
    return num, mod, r


def verify_record(record):
    key, i, j = record['key'], record['i'], record['j']
    n, s, r = parameters(key, i, j)
    require(not verify_class(n, s, r, record['sides']), 'nonempty divisor list')
    return key, i, j, sum(map(len, record['sides']))


def main():
    sys.set_int_max_str_digits(0)
    require(len(sys.argv) <= 2, 'usage: VerifyEuler.py [certificate.json.gz]')
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / 'Certificate.json.gz'
    with gzip.open(path, 'rt', encoding='ascii') as f:
        cert = json.load(f)
    require(cert['version'] == 1 and cert['records'], 'empty or unrecognized packet')
    seen = set()
    for rec in cert['records']:
        key, i, j, window_count = verify_record(rec)
        require((key, i, j) not in seen, 'duplicate Euler domain')
        seen.add((key, i, j))
        print(f'PASS {key} a>={i}, b>={j}: {window_count} complete windows; s^3<Z<s^4')


if __name__ == '__main__':
    main()
