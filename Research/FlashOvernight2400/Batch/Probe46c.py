"""(19,46) q^6 closest open cells: structural decomposition of D and search for
new certified prime roots.  Discovery side; frozen modules are read-only."""
import sys, json, time
from pathlib import Path
from math import gcd, prod

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
sys.set_int_max_str_digits(0)
import Other46 as O

C, B = O.C, O.B
q, g0, g1, Dp = O.q, O.g0, O.g1, O.D
CELLS = [(16, 16), (10, 2), (4, 18), (16, 6), (2, 14), (2, 26)]


def sigfull(p, f):
    return (p ** (f + 1) - 1) // (p - 1)


def factors_known(D, primes):
    known, rem = {}, D
    for p in primes:
        if rem % p == 0:
            e = 0
            while rem % p == 0:
                rem //= p
                e += 1
            known[p] = e
            if rem == 1:
                break
        if p * p > rem:
            break
    return known, rem


def primes_upto(n):
    c = bytearray([1]) * (n + 1)
    c[0] = c[1] = 0
    for i in range(2, int(n ** 0.5) + 1):
        if c[i]:
            c[i * i::i] = bytearray(len(c[i * i::i]))
    return [i for i in range(2, n + 1) if c[i]]


def main():
    import sympy
    from sympy import factorint
    vs, ee, ck = O.extras()
    vset = set(vs)
    primes = primes_upto(10 ** 6)
    print("graph vertices", len(vset), "edges", len(ee), flush=True)
    for f, g in CELLS:
        st = C.State([(19, 46), (q, 6), (g0, f), (Dp, g)])
        rr, ed = O.graph(st, vs, ee, 1)
        known, rem = factors_known(st.D, primes)
        rootset = set(rr)
        print(f"=== cell {f},{g}  Ddig={len(str(st.D))} remdig={len(str(rem))}", flush=True)
        # structured blocks of sigma(g0^f) and sigma(Dp^g)
        for base, name, e in ((g0, 'A6', f), (Dp, 'Dp', g)):
            n = e + 1
            bl = []
            for d in range(2, n + 1):
                if n % d == 0:
                    # Phi_d(base)
                    x = sympy.cyclotomic_poly(d, sympy.Symbol('x')).subs(sympy.Symbol('x'), base)
                    bl.append((d, int(x)))
            print(f"  sigma({name}^{e}) blocks " + ", ".join(f"Phi{d}:{x.bit_length()}b" for d, x in bl), flush=True)
            for d, x in bl:
                # which of its prime factors are known/roots?
                gx, rx = factors_known(x, primes)
                rootf = [p for p in gx if p in rootset]
                nonroot = [p for p in gx if p not in rootset]
                print(f"    Phi{d}({name}): smallfactors={[(p,e) for p,e in gx.items()]} "
                      f"roots={rootf} nonroot={nonroot} rem={rx.bit_length()}b", flush=True)
                if rx.bit_length() <= 120 and rx > 1:
                    if sympy.isprime(rx):
                        print("      residual is PRIME", rx, flush=True)
        print(f"  D known: {[(p,e) for p,e in known.items()]}  rem={rem.bit_length()}b", flush=True)


if __name__ == '__main__':
    assert __debug__
    t0 = time.time()
    main()
    print("seconds", round(time.time() - t0, 1))
