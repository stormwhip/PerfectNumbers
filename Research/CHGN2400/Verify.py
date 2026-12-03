"""Cold CHGN divisor-window verifier. Only standard-library imports."""
import gzip
import json
from functools import reduce
from math import comb, gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUNDLED_SCOPE = {('31,268:A', 30), ('31,268:C', 27), ('13,618:Z', 166)}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def integer(x):
    require(type(x) is int, 'expected integer')
    return x


def ceildiv(a, b):
    return -(-a // b)


def polyval(a, x, modulus=0):
    v = 0
    for c in reversed(a):
        v = v * x + c
        if modulus:
            v %= modulus
    return v


def primitive(a):
    a = list(a)
    while a and not a[-1]:
        a.pop()
    if not a:
        return a
    g = reduce(gcd, a)
    return [v // g for v in a]


def pseudo_remainder(a, b):
    a = primitive(a)
    while a and len(a) >= len(b):
        k, c, d = len(a) - len(b), a[-1], b[-1]
        g = gcd(c, d)
        a = [v * (d // g) for v in a]
        for i, v in enumerate(b):
            a[i + k] -= (c // g) * v
        a = primitive(a)
    return a


def polygcd(a, b):
    a, b = primitive(a), primitive(b)
    while b:
        if len(b) == 1:
            return [1]
        a, b = b, pseudo_remainder(a, b)
    return a


def polydivide_exact(a, b):
    """Exact Z[w] division for a primitive divisor of a primitive dividend."""
    a = list(a)
    out = [0] * (len(a) - len(b) + 1)
    for k in reversed(range(len(out))):
        q, rem = divmod(a[k + len(b) - 1], b[-1])
        require(rem == 0, 'noninteger polynomial quotient')
        out[k] = q
        for i, v in enumerate(b):
            a[i + k] -= q * v
    require(not any(a), 'polynomial remainder')
    return out


def deriv(a):
    return [i * a[i] for i in range(1, len(a))]


def integer_roots(a, lo, hi):
    """All integer roots in [lo,hi], including repeated roots (listed once).

    Search primes for which every field root is simple. A good prime exists
    after square-free reduction (only finitely many divide the discriminant
    or leading coefficient). Exhaustive roots mod p and unique Hensel paths
    cover all integers; make the modulus greater than the interval length.
    """
    a = primitive(a)
    require(a, 'zero root polynomial')
    if lo > hi or len(a) == 1:
        return []
    if len(a) > 2:
        a = polydivide_exact(a, polygcd(a, deriv(a)))
    if len(a) == 2:
        x, rem = divmod(-a[0], a[1])
        return [x] if rem == 0 and lo <= x <= hi else []
    da = deriv(a)
    p = 2
    while True:
        if all(p % q for q in range(2, isqrt(p) + 1)) and a[-1] % p:
            roots = [x for x in range(p) if not polyval(a, x, p)]
            if all(polyval(da, x, p) for x in roots):
                break
        p += 1
    m = p
    while roots and m <= hi - lo:
        mm = m * m
        roots = [(x - polyval(a, x, mm) * pow(polyval(da, x, m), -1, m)) % mm
                 for x in roots]
        m = mm
    roots = [lo + (x - lo) % m for x in roots]
    return sorted(x for x in roots if x <= hi and polyval(a, x) == 0)


def row_polynomials(n, c, h, u):
    require(1 <= u < h <= 64, 'invalid lattice parameters')
    return [[n ** (u - j) * comb(j, k) * c ** (j - k) for k in range(j + 1)]
            if j <= u else [0] * (j - u) + [comb(u, k) * c ** (u - k) for k in range(u + 1)]
            for j in range(h)]


def in_lattice(rows, coefficients):
    """Recover the integer row combination by triangular back-substitution."""
    require(isinstance(coefficients, list) and len(coefficients) == len(rows),
            'wrong coefficient dimension')
    a = [integer(v) for v in coefficients]
    for j in reversed(range(len(rows))):
        q, rem = divmod(a[j], rows[j][j])
        require(rem == 0, 'not in the integer row lattice')
        if q:
            for i in range(j):
                a[i] -= q * rows[j][i]
    return True


def window_parameters(n, s, r, lo, hi):
    mid = (lo + hi) // 2
    X = max(1, hi - mid)
    D = s * lo + r
    c = (mid + r * pow(s, -1, n)) % n
    return mid, X, D, c


def verify_window(n, s, r, lo, hi, proof):
    if proof == 'direct':
        require(0 <= hi - lo < 16, 'direct window too large')
        return [s * x + r for x in range(lo, hi + 1) if n % (s * x + r) == 0]
    require(isinstance(proof, list) and len(proof) == 3, 'malformed window proof')
    h, u, coefficients = proof
    integer(h); integer(u)
    require(isinstance(coefficients, list) and 1 <= len(coefficients) <= h, 'no short polynomials')
    mid, X, D, c = window_parameters(n, s, r, lo, hi)
    rows = row_polynomials(n, c, h, u)
    polys = []
    for coeffs in coefficients:
        in_lattice(rows, coeffs)
        norm = sum(abs(v) * X ** j for j, v in enumerate(coeffs))
        require(0 < norm < D ** u, 'strict norm inequality failed (or zero vector)')
        polys.append(primitive(coeffs))
    # A common integer root must occur modulo every prime. This cheap exact
    # screen usually avoids a large rational-polynomial GCD altogether.
    for p in (2, 3, 5, 7, 11, 13, 17, 19):
        if not any(all(polyval(a, x, p) == 0 for a in polys) for x in range(p)):
            return []
    g = reduce(polygcd, polys, [])
    return [s * (mid + w) + r for w in integer_roots(g, lo - mid, hi - mid)
            if n % (s * (mid + w) + r) == 0]


def sides(n, s, r):
    """Direct d<=sqrt(n), reciprocal e=n/d<sqrt(n) for d>sqrt(n).

    Lower bounds d>=2 and e>=1 keep prime candidates and exclude only d=1.
    """
    require(1 < s < n and 0 < r < s and gcd(n, s) == gcd(r, s) == 1,
            'invalid unit progression')
    for lower, upper, residue in ((2, isqrt(n), r),
                                  (1, n // (isqrt(n) + 1), n * pow(r, -1, s) % s)):
        yield residue, ceildiv(lower - residue, s), (upper - residue) // s


def verify_class(n, s, r, windows):
    require(isinstance(windows, list) and len(windows) == 2, 'missing direct or reciprocal side')
    divisors = []
    for i, ((residue, start, end), claims) in enumerate(zip(sides(n, s, r), windows)):
        require(isinstance(claims, list), 'malformed side')
        current = start
        for claim in claims:
            require(isinstance(claim, list) and len(claim) == 2, 'malformed endpoint claim')
            hi, proof = claim
            integer(hi)
            require(current <= hi <= end, 'invalid window endpoint (overcoverage or overlap)')
            for d in verify_window(n, s, residue, current, hi, proof):
                result = d if i == 0 else n // d
                require(result >= 2 and result % s == r and n % result == 0, 'invalid divisor')
                divisors.append(result)
            current = hi + 1
        require(current == (end + 1 if start <= end else start), 'coverage gap')
    return sorted(divisors)


def case(name, depth):
    """Canonical cyclotomic block and both exact primitive cube-root classes."""
    require(type(depth) is int and 1 <= depth <= 619, 'invalid depth')
    base, ell, remove, p = {
        '31,268:A': (31, 269, 3229, 3229),
        '31,268:C': (3229, 103, 1, 3229),
        '13,618:Z': (13, 619, 1, 13),
    }[name]
    geom, rem = divmod(base ** ell - 1, base - 1)
    require(rem == 0, 'not an exact geometric sum')
    n, rem = divmod(geom, remove)
    require(rem == 0, 'not an exact cyclotomic quotient')
    require(all(all(t % j for j in range(2, isqrt(t) + 1)) for t in (p, ell)),
            'expected prime modulus and index')
    require(base % ell != 1, 'factor at cyclotomic index is not excluded')
    step = 2 * ell
    require(gcd(p, step) == 1, 'CRT moduli not coprime')
    roots = integer_residues(p, depth)
    pp = p ** depth
    s = pp * step
    residues = sorted((x + pp * ((1 - x) * pow(pp, -1, step) % step)) % s for x in roots)
    return n, s, residues


def integer_residues(p, depth):
    roots = [x for x in range(p) if (x * x + x + 1) % p == 0]
    require(len(roots) == 2 and all((2 * x + 1) % p for x in roots), 'unexpected cube roots')
    pp = p
    for _ in range(1, depth):
        roots = [x + pp * (-(x*x+x+1) // pp * pow(2*x+1, -1, p) % p) for x in roots]
        pp *= p
    require(all((x*x+x+1) % pp == 0 for x in roots), 'bad Hensel lift')
    return roots


def verify_lte_corollary(name, depth, n):
    """Also certify the size comparisons used for the order-three LTE corollary."""
    B = 10 ** 2400
    if name.startswith('31,268:'):
        X = 31 ** 268 * 3229 ** 102
        require(gcd(X, n) == 1, 'block overlaps the exact prefix')
        # Every nontrivial block divisor is at least 2*103+1.
        require(X * 207 ** (3229 - 1) > B, 'length can be a multiple of 3229')
    elif name == '13,618:Z':
        X = 13 ** 618
        require(gcd(X, n) == 1, 'block overlaps the exact prefix')
        # Every nontrivial block divisor is at least 2*619+1.
        require(X * 1239 ** (13 ** 3 - 1) > B, 'length can be a multiple of 13^3')
        # If 3*13 divides h+1, then h>=38 and X*x^38<=B. This bound
        # forces 2*x^2 < 13^(depth-2), so w+v13(h+1) <= depth-1.
        require(depth >= 2 and X * 13 ** (19 * (depth - 2)) > 2 ** 19 * B,
                '13-shift budget not established')


def verify_record(record):
    name, depth = record['case'], record['depth']
    n, s, residues = case(name, depth)
    classes = record['classes']
    require(isinstance(classes, list) and len(classes) == len(residues), 'missing CRT class')
    require(n < s ** 4 and s ** 3 < n, 'not a strictly quartic-to-cubic pilot')
    for r, windows in zip(residues, classes):
        require(not verify_class(n, s, r, windows), 'genuine divisor: case not empty')
    verify_lte_corollary(name, depth, n)
    return name, depth, sum(len(side) for sides_ in classes for side in sides_)


def main():
    import sys
    sys.set_int_max_str_digits(0)
    require(len(sys.argv) <= 2, 'usage: Verify.py [certificate.json.gz]')
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / 'Certificate.json.gz'
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        cert = json.load(f)
    require(cert['version'] == 2 and cert['records'], 'unexpected version or empty certificate')
    seen = set()
    for record in cert['records']:
        name, depth, windows = verify_record(record)
        require((name, depth) not in seen, 'duplicate case')
        seen.add((name, depth))
        print(f'PASS {name}, depth >= {depth}, s^3 < Z < s^4, {windows} covered windows')
    if path.resolve() == (HERE / 'Certificate.json.gz').resolve():
        require(seen == BUNDLED_SCOPE, 'bundled case coverage mismatch')


if __name__ == '__main__':
    main()
