"""(19,30) exact-cell library: rebuild the 214 exact live cells from T and
compute square-completion lower bounds, with Euler-position branching.

Only reads frozen baseline modules (Compose, PrimeCheck) and frozen E/report
data; writes nothing.
"""
from pathlib import Path
import sys
from math import gcd, prod, isqrt

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / 'Research'
sys.path.insert(0, str(R / 'Nov25/Compose'))
sys.path.insert(0, str(R / 'RootFiveNext'))
import Compose as C          # noqa: E402
import PrimeCheck as pc      # noqa: E402

B = 10**2400
P, E = 19, 30
T = 243270318891483838103593381595151809701
Q1 = 48837672001
Q2 = 1517447385988826624856071573502814124388188817307601190223067900871037679977
Q12 = 130027
Q18 = 42409
PIVOT = {1: Q1, 2: Q2, 12: Q12, 18: Q18}
# certified factorizations of P_f = D_f / q_f  (E report s3); for f=12,18 the
# residual C_f is composite and unfactored (only the pivot is certified).
PFAC = {1: [(24229, 1), (32579, 1), (886799, 1), (327689, 1), (10857851, 1)],
        2: [(3, 1), (13, 1)],
        12: [],
        18: []}
# D_new = P_f * sig_odd(q_f,h) (pivot q_f is cancelled from the support), so
# for f=12,18 the only known part of P_f is empty: C_f is composite/unfactored.
CFAC = {12: [], 18: []}


def live(s):
    return (not s.conflict and s.base <= B and
            prod(C.sigma(z, f) for z, f in s.rows.items()) <= 2 * s.X)


def domain(P0, q):
    """Exact admissible valuation set of pivot q above prefix P0 (complete)."""
    s = C.State(P0)
    assert live(s) and s.D % q == 0
    c = C.valuation(s.D, q)
    scale = s.base // q**c
    cells = {}
    f = c
    while scale * q**f <= B:
        if s.possible(q, f, c):
            st = C.State(list(P0) + [(q, f)])
            if live(st):
                cells[f] = st
        f += 1
    return cells, f


def all_cells():
    """dict f -> dict h -> State, rebuilt exactly from T."""
    out = {}
    for f in (1, 2, 12, 18):
        cells, tail = domain([(P, E), (T, f)], PIVOT[f])
        out[f] = (cells, tail)
    return out


def prime_list(limit):
    bs = bytearray([1]) * (limit + 1)
    bs[0:2] = b'\x00\x00'
    for i in range(2, isqrt(limit) + 1):
        if bs[i]:
            bs[i * i::i] = bytearray(len(range(i * i, limit + 1, i)))
    return [i for i in range(2, limit + 1) if bs[i]]


def next_prime_above(n):
    if n < 2:
        return 2
    k = n + 1
    if k % 2 == 0:
        k += 1
    while True:
        if pc.prime64(k):
            return k
        k += 2


def val(n, p):
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def strip_known(D, fac):
    """Divide out a known certified factorization fac=[(p,e),...]; return
    dict prime->exponent removed and the remaining cofactor."""
    n = D
    known = {}
    for p, e in fac:
        d = val(n, p)
        assert d >= e, (p, e, d)
        n //= p**d
        known[p] = known.get(p, 0) + d
    return known, n


def trial_strip(n, primes, start=0):
    """Trial-divide n by primes[start:]; return dict and cofactor."""
    known = {}
    for i in range(start, len(primes)):
        p = primes[i]
        if n % p == 0:
            d = val(n, p)
            known[p] = known.get(p, 0) + d
            n //= p**d
            if n == 1:
                break
    return known, n


def cell_data(f, h, st):
    """Strip the certified part of the cell's exact D.  Returns dict with the
    known prime->exponent map (all primes < 2^64, certified by deterministic
    Miller-Rabin), the residual U, and the fixed-Euler flag."""
    D = st.D
    known = {}
    if f in PFAC:
        k1, n = strip_known(D, PFAC[f])
        known.update(k1)
    else:
        # P_f for f=12,18 has the certified pivot only
        k1, n = strip_known(D, CFAC[f])
        known.update(k1)
    return known, n


def euler_bound(base, known, U, fixed_euler, R):
    """General Euler-branch square-completion lower bound.

    known: dict certified prime -> v_p(D) (>=1); every prime in known is
           certified deterministic-prime (all are < 2^64 in our runs).
    U: unfactored cofactor of D (coprime to known primes); every prime factor
       of U is > R (certified by complete trial division up to R).
    fixed_euler: True iff the Euler prime is a known row prime (so not in D).
    Returns (bound, dict case -> bound); bound = min over all Euler positions,
    hence a valid lower bound for N in every branch of the cell.
    """
    odd = {p: d for p, d in known.items() if d % 2}
    rad = prod(odd)
    U1 = (U == 1)
    Usq = (isqrt(U) ** 2 == U)
    # any odd-exponent prime of U is a prime > R; call its lower bound K.
    K = next_prime_above(R) if not Usq else 1
    cases = {}
    if fixed_euler:
        b = base * rad * K
        return b, {'fixE': b}
    # ---- non-fixed: Euler position is not forced by the rows ----
    # E0: Euler is not one of the certified primes of D.  If U%4 == 3 the
    #     kernel of U contains a 3 mod 4 prime, which can never be Euler, so
    #     one gain >= K survives; otherwise (U%4==1 / U square / U==1) the
    #     Euler prime may be the only kernel prime => no U gain (pessimistic).
    if (not U1) and (not Usq) and U % 4 == 3:
        b0 = base * rad * K
    else:
        b0 = base * rad
    cases['E0'] = b0
    best = b0
    # E=z: Euler prime equals one certified prime z = 1 mod 4.  Then every
    # other odd-d prime keeps its parity gain and a fortiori the U-kernel gain
    # K is kept (kernel primes are coprime to z).  Euler exponent a = 1 mod 4
    # with a >= v_z(D), so z itself contributes gain z^(a-d).
    for z, d in known.items():
        if z % 4 != 1:
            continue
        a = d
        while a % 4 != 1:
            a += 1
        gain = z ** (a - d)
        b = base * (rad // z if d % 2 else rad) * gain * K
        cases['E%d' % z] = b
        if b < best:
            best = b
    # EU: Euler prime is a prime of U.  Certified odd-d primes all keep gain;
    # the U-kernel gain is lost unless U%4==3 (a 3 mod 4 kernel prime is never
    # Euler, and it is distinct from the 1 mod 4 Euler prime).
    if (not U1) and (not Usq) and U % 4 == 3:
        bU = base * rad * K
    else:
        bU = base * rad
    cases['EU'] = bU
    if bU < best:
        best = bU
    return best, cases


def bound_E_style(base, known, U, fixed_euler, R):
    """E-group closure() formula, reproduced for cross-checks (R = sieve bound)."""
    odd = sorted(p for p, d in known.items() if d % 2)
    drop = 0
    if not fixed_euler:
        cand = [p for p in odd if p % 4 == 1]
        drop = max(cand) if cand else 0
    ex = prod(p for p in odd if p != drop)
    usq = isqrt(U) ** 2 == U
    usable = (not usq) and (fixed_euler or U % 4 == 3)
    extra = next_prime_above(R) if usable else 1
    return base * ex * extra
