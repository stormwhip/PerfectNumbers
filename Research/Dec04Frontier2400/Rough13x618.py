"""Certify a lower bound for the ordinary odd-multiplicity factor at (13,618).

Uses only exact modular powers. Composite candidates may be tested as well;
pre-sieving removes only proper multiples of small primes, and the check
rejects any integer candidate dividing the cyclotomic block.
"""
import argparse
from math import gcd, isqrt
from time import perf_counter

P, E, INDEX = 13, 618, 619
TARGET = 2_000_000_000_000
STEP = 4 * P * INDEX


def prime_by_trial(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


def audit(limit, band=131072):
    if type(limit) is not int or not INDEX < limit <= TARGET or band < 1:
        raise ValueError("limit/band outside the verifier's range")
    if not (prime_by_trial(P) and prime_by_trial(INDEX) and INDEX > P):
        raise ValueError("cyclotomic index assumptions fail")
    a = (P**INDEX - 1) // (P - 1)
    if a % 4 != 3 or gcd(a, STEP) != 1:
        raise ValueError("mod-4 witness or coprimality assumptions fail")
    squares = {x*x % P for x in range(1, P)}
    # r ≡ 1 (mod 2·INDEX) by order; r ≡ 3 (mod 4) is the native
    # non-Euler witness condition; reciprocity for P=13 makes r a square mod P.
    classes = [r for r in range(1, STEP, 2) if r % (2*INDEX) == 1 and r % 4 == 3 and r % P in squares]
    if len(classes) != (P - 1) // 2:
        raise ValueError("incomplete reciprocity class enumeration")
    small = [s for s in range(2, 256) if prime_by_trial(s) and STEP % s]
    if any(a % s == 0 for s in small):
        raise ValueError("unexpected presieving prime dividing the cyclotomic block")
    strikes = [(s, pow(STEP, -1, s)) for s in small]
    raw = checked = fermat = 0
    for r in classes:
        stop = (limit-r)//STEP + 1
        if stop <= 0:
            continue
        raw += stop
        offsets = [(s, -r*inverse % s) for s, inverse in strikes]
        for lo in range(0, stop, band):
            n = min(band, stop-lo)
            live = bytearray(b'\x01')*n
            for s, residue in offsets:
                k = (residue-lo) % s
                if k < n:
                    live[k::s] = bytes(1+(n-1-k)//s)
            for i, good in enumerate(live):
                if not good:
                    continue
                value = r + STEP*(lo+i)
                checked += 1
                if pow(P, INDEX, value) == 1:
                    fermat += 1
                    if a % value == 0:
                        raise ValueError(f"candidate divisor found: {value}")
    bound = P**E * a * (limit + 1)
    return {"limit": limit, "classes": classes, "raw": raw,
            "modularTests": checked, "fermatPasses": fermat,
            "floor10": len(str(bound))-1}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=TARGET)
    args = parser.parse_args()
    start = perf_counter()
    print(audit(args.limit))
    print(f"wallSeconds={perf_counter()-start:.3f}")


if __name__ == "__main__":
    main()
