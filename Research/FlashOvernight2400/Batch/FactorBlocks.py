"""Factor the small structured residuals of the (19,46) open-cell D blocks."""
import sys, time
from pathlib import Path
sys.set_int_max_str_digits(0)
import sympy
from sympy import factorint, isprime
from math import gcd

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
import Other46 as O
q, g0, Dp = O.q, O.g0, O.D
A6 = g0
BITS = {}


def phi(base, d):
    return int(sympy.cyclotomic_poly(d, sympy.Symbol('x')).subs(sympy.Symbol('x'), base))


def try_factor(name, n, tlimit=240):
    print(f"--- {name} bits={n.bit_length()} prime={isprime(n)}", flush=True)
    if isprime(n):
        return {n: 1}
    t0 = time.time()
    try:
        f = factorint(n, limit=10 ** 6)
    except Exception as e:
        print("  factorint ERR", repr(e)[:120], flush=True)
        return None
    print("  factors", f, "elapsed", round(time.time() - t0, 1), flush=True)
    return f


def main():
    res = {}
    # (10,2): Phi3(Dp)/769
    p3 = phi(Dp, 3)
    assert p3 % 769 == 0
    res['Phi3Dp/769'] = try_factor('Phi3(Dp)/769', p3 // 769)
    # (2,14),(2,26): Phi3(A6)/3
    p3a = phi(A6, 3)
    assert p3a % 3 == 0
    res['Phi3A6/3'] = try_factor('Phi3(A6)/3', p3a // 3)
    # (16,6): Phi7(Dp)/7
    p7 = phi(Dp, 7)
    assert p7 % 7 == 0
    res['Phi7Dp/7'] = try_factor('Phi7(Dp)/7', p7 // 7)
    # (4,18): Phi5(A6)/(5*101*421)
    p5 = phi(A6, 5)
    den = 5 * 101 * 421
    assert p5 % den == 0, p5 % den
    res['Phi5A6/den'] = try_factor('Phi5(A6)/(5*101*421)', p5 // den)
    # (2,14): Phi15(Dp)  (402b)
    p15 = phi(Dp, 15)
    res['Phi15Dp'] = try_factor('Phi15(Dp)', p15)
    print("=== summary ===", flush=True)
    for k, v in res.items():
        print(k, "->", v, flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
