"""G: independent bounded square-kernel lower bounds for the three anonymous
   cyclotomic blocks of canonical key (3,12).

For D = Phi_d(b) with d an odd prime, b % d != 1 and gcd(D, 2d*b*(b-1)) = 1,
every prime divisor r of D has ord_r(b) = d, hence r = 1 (mod 2d).  The
positive squarefree kernel K = D/g^2 satisfies

    K = 1 (mod 2d)     and     K = D (mod 8).

For every auxiliary prime w the residue class of K modulo w is further
restricted by: no z with K z^2 = D (mod w) is impossible.  A CRT wheel over
w = 3,5,7,...,47 keeps only residues that can survive all restrictions.  Every
surviving integer K <= U is then tested directly: a true kernel needs K | D and
D/K a perfect square.  If no candidate passes, K > U.

This is a superset search (non-squarefree K included), so it is conservative.
"""
from math import gcd, isqrt

def primes_upto(n):
    out = []
    for x in range(3, n + 1, 2):
        if all(x % y for y in range(3, isqrt(x) + 1, 2)):
            out.append(x)
    return out

def kernel_bound(b, d, U):
    """Return (endpoint, number_of_surviving_candidates) proving K > U."""
    D = (b ** d - 1) // (b - 1)
    assert d >= 3 and d % 2 == 1
    assert all(d % y for y in range(3, isqrt(d) + 1, 2)) and d != 1   # d prime
    assert b % d != 1
    assert gcd(D, 2 * d * b * (b - 1)) == 1        # ord_r(b) = d for r | D
    assert isqrt(D) ** 2 != D                      # D nonsquare
    base_mod = 8 * d
    # K = 1 (mod 2d) and K = D (mod 8): solve one residue
    base = 1
    while base % 8 != D % 8:
        base += 2 * d
    assert base % (2 * d) == 1
    allowed = [base]
    M = base_mod
    used = []
    for w in primes_upto(47):
        R = {x for x in range(w) if any((x * z * z - D) % w == 0 for z in range(w))}
        nxt = []
        for a in allowed:
            for bb in R:
                y = a + M * ((bb - a) * pow(M, -1, w) % w)
                if y <= U:
                    nxt.append(y)
        allowed = sorted(set(nxt))
        M *= w
        used.append(w)
        if not allowed or M > U:
            break
    assert M > U, (M, U, 'wheel modulus too small')
    n = 0
    for a in allowed:
        for K in range(a, U + 1, M):
            n += 1
            assert not (D % K == 0 and isqrt(D // K) ** 2 == D // K), ('hit', K)
    return U, n, used

if __name__ == '__main__':
    blocks = [
        ('Phi_103(398581)', 398581, 103, 150000000000),
        ('Phi_109(398581)', 398581, 109, 120000000000),
        ('Phi_97(797161)', 797161, 97, 90000000000),
    ]
    for name, b, d, U in blocks:
        U2, n, used = kernel_bound(b, d, U)
        print('%s : K > %d  (wheel primes %s, surviving candidates %d)'
              % (name, U2, used[:3] + ['...'] + used[-2:], n))
