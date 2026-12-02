"""Offline primality for V22. No network, probable-prime fallback or trusted flags.

A registry is strict JSON: {"schema":"V22ECPP1","ecpp":{"N":[rows...]}}.
Each row is [n,t,k,a,[x,y]], in the repository's existing Atkin-style format.
Integer values can be JSON integers or canonical decimal strings; subject keys
must be decimal strings. The curve is y² = x³ + a*x + b, with b recovered
from the supplied point. Loading certifies every chain before publishing any
subject. The callable registry also handles primes below 2**64 via exact MR64.
"""
from __future__ import annotations

import argparse
import gzip
from dataclasses import dataclass
from hashlib import sha256
import json
from math import gcd, isqrt
from pathlib import Path
import re

MR_LIMIT = 1 << 64
MAX_FILE_BYTES = 4_000_000
MAX_BITS = 8192
MAX_DIGITS = 2467  # ceil(MAX_BITS * log10(2))
MAX_SUBJECTS = 128
MAX_LEVELS = 128
DECIMAL = re.compile(r"0|-?[1-9][0-9]*", re.ASCII)
Q46 = (19**47 - 1) // 18
_Q46_ARCHIVE_SHA256 = "ba8eefff35a63aa1dc0c45fb0cd29d565d4f017ed9a2caa200f5930599a5d72b"


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _integer(x):
    if type(x) is str:
        _require(len(x) <= MAX_DIGITS + 1 and DECIMAL.fullmatch(x),
                 "invalid certificate integer")
        x = int(x)
    _require(type(x) is int and x.bit_length() <= MAX_BITS,
             "non-integer or oversized certificate value")
    return x


def prime64(n):
    """Deterministic for exactly the unsigned 64-bit range."""
    if type(n) is not int or not 2 <= n < MR_LIMIT:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        y = pow(a, d, n)
        if y in (1, n - 1):
            continue
        for _ in range(s - 1):
            y = y * y % n
            if y == n - 1:
                break
        else:
            return False
    return True


def _level(current, row):
    _require(type(row) is list and len(row) == 5, "invalid ECPP row shape")
    n, t, k, a = map(_integer, row[:4])
    point = row[4]
    _require(type(point) is list and len(point) == 2, "invalid ECPP point")
    x, y = map(_integer, point)
    _require(n == current and n >= MR_LIMIT and gcd(n, 6) == 1,
             "ECPP subject mismatch or illegal modulus")
    _require(isqrt(n)**2 != n, "square ECPP modulus")
    m = n + 1 - t
    _require(t*t < 4*n and 0 < k <= m and m % k == 0, "invalid ECPP trace or factor")
    q = m // k
    # The right side strictly dominates (n**(1/4)+1)**2, so enforcing this
    # integer inequality suffices for every potential p <= sqrt(n).
    _require((isqrt(isqrt(n)) + 2)**2 < q < n, "ECPP pivot outside safe Hasse bound")

    a, x, y = a % n, x % n, y % n
    b = (y*y - x*x*x - a*x) % n
    _require(gcd(4*a*a*a + 27*b*b, n) == 1, "singular ECPP curve")

    def on_curve(p):
        if p is None:
            return True
        u, v = p
        return (v*v - u*u*u - a*u - b) % n == 0

    def add(p, r):
        if p is None:
            return r
        if r is None:
            return p
        u, v = p
        w, z = r
        if u == w:
            if (v + z) % n == 0:
                return None  # opposite points, including doubling at y=0
            _require(v == z, "mixed equality on the ECPP curve")
            numerator, denominator = 3*u*u + a, 2*v
        else:
            numerator, denominator = z - v, w - u
        # This enforces the same arithmetic simultaneously over every prime
        # divisor of n, not just over a ring in which some division may fail.
        _require(gcd(denominator, n) == 1, "nonunit ECPP slope denominator")
        slope = numerator * pow(denominator, -1, n) % n
        new_x = (slope*slope - u - w) % n
        out = new_x, (slope*(u - new_x) - v) % n
        _require(on_curve(out), "ECPP operation left the curve")
        return out

    def mul(scalar, p):
        out = None
        for digit in bin(scalar)[2:]:
            out = add(out, out)
            if digit == "1":
                out = add(out, p)
        return out

    start = (x, y)
    _require(on_curve(start), "ECPP starting point is not on the curve")
    partial = mul(k, start)
    _require(partial is not None and mul(q, partial) is None, "ECPP order test failed")
    # Once q is proved prime, partial reduces to an affine point of order q
    # over each prime divisor p of n. Hasse then rules out p <= sqrt(n).
    return q


def certify_ecpp(subject, rows):
    """Return True iff a complete nonempty chain passes; invalid input raises."""
    subject = _integer(subject)
    _require(subject >= MR_LIMIT and type(rows) is list and 0 < len(rows) <= MAX_LEVELS,
             "invalid ECPP subject or chain length")
    current = subject
    for row in rows:
        current = _level(current, row)
    _require(prime64(current), "ECPP chain must terminate at a proven 64-bit prime")
    return True


def _unique(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, f"duplicate registry key {key!r}")
        result[key] = value
    return result


def _bad_constant(raw):
    raise ValueError(f"non-integer JSON number {raw}")


@dataclass(frozen=True, init=False)
class PrimeRegistry:
    subjects: frozenset[int]

    def __init__(self, chains):
        _require(type(chains) is dict and len(chains) <= MAX_SUBJECTS,
                 "invalid ECPP subject table")
        certified = set()
        for key, rows in chains.items():
            _require(type(key) is str, "ECPP subject key must be a decimal string")
            subject = _integer(key)
            certify_ecpp(subject, rows)
            certified.add(subject)
        object.__setattr__(self, "subjects", frozenset(certified))

    def __call__(self, n):
        if type(n) is not int:
            return False
        return prime64(n) if n < MR_LIMIT else n in self.subjects


def load_registry(path):
    """Read and independently check an explicit V22ECPP1 registry file."""
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_FILE_BYTES + 1)
    _require(len(raw) <= MAX_FILE_BYTES, "ECPP registry exceeds the byte limit")
    try:
        data = json.loads(raw.decode("ascii"), object_pairs_hook=_unique,
                          parse_int=_integer, parse_float=_bad_constant,
                          parse_constant=_bad_constant)
    except (UnicodeError, RecursionError) as e:
        raise ValueError("invalid ECPP registry encoding or nesting") from e
    _require(type(data) is dict and set(data) == {"schema", "ecpp"}
             and data["schema"] == "V22ECPP1", "invalid ECPP registry schema")
    return PrimeRegistry(data["ecpp"])


def _historical_q46(path):
    # The digest pins one already committed archive before decompression. Its
    # contents are not a primality oracle: the selected chain is always replayed.
    with Path(path).open("rb") as stream:
        raw = stream.read(4835)
    _require(len(raw) == 4834 and sha256(raw).hexdigest() == _Q46_ARCHIVE_SHA256,
             "unexpected q46 archive bytes")
    fields = json.loads(gzip.decompress(raw), object_pairs_hook=_unique)
    chains = {str(Q46): fields["ecpp"][str(Q46)]}
    return PrimeRegistry(chains), chains


def _decimal_json_subjects(chains):
    """Avoid emitting numbers that other JSON stacks might round as floats."""
    return {n: [[str(v) for v in row[:4]] + [[str(v) for v in row[4]]]
                for row in rows]
            for n, rows in chains.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--registry", type=Path)
    modes.add_argument("--historical-q46", type=Path, metavar="PINNED_DEEPLEAVES_JSON_GZ",
                       help="independently replay the original q=σ(19^46) chain")
    parser.add_argument("--emit-registry", action="store_true",
                        help="with --historical-q46, emit the validated JSON registry to stdout")
    args = parser.parse_args()
    if args.emit_registry and args.historical_q46 is None:
        parser.error("--emit-registry requires --historical-q46")
    try:
        if args.registry is not None:
            registry = load_registry(args.registry)
        else:
            registry, chains = _historical_q46(args.historical_q46)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")
    if args.emit_registry:
        print(json.dumps({"schema": "V22ECPP1", "ecpp": _decimal_json_subjects(chains)},
                         separators=(",", ":")))
        return
    for subject in sorted(registry.subjects):
        print(f"PRIME {subject}")
    print(f"PASS {len(registry.subjects)} ECPP subjects")


if __name__ == "__main__":
    main()
