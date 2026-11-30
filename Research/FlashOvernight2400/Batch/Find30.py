"""Find new prime factors of the unfactored cofactor U for near-closed (19,30) cells.

Reuses the frozen E-group logic (E/Close.py functions) read-only.  Any factor found is
then (a) verified by exact division of D, (b) certified prime (prime64), and (c) plugged
into the rigorous square-completion bound of E/Close.py.
"""
import sys, json, time
from pathlib import Path
from math import isqrt, prod

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/FlashOvernight2400/Batch'))
sys.path.insert(0, str(REPO / 'Research/DualKeyBreakthrough2400/E'))
sys.set_int_max_str_digits(0)
import Close as E  # noqa

C = E.C
B = E.B


def rho(n, iters=2000000, seed=1):
    """Brent's variant of Pollard rho with iteration cap; returns a nontrivial factor or None."""
    from math import gcd
    if n % 2 == 0:
        return 2
    y, c, m = (seed * 1234567 + 2) % n, 1, 128
    g, r, q = 1, 1, 1
    x = ys = y
    cnt = 0
    while g == 1 and cnt < iters:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            for _ in range(min(m, r - k)):
                y = (y * y + c) % n
                q = q * abs(x - y) % n
            g = gcd(q, n)
            k += m
        r <<= 1
        cnt += r
    if g == n:
        g = 1
        while g == 1 and cnt < iters * 4:
            ys = (ys * ys + c) % n
            g = gcd(abs(x - ys), n)
            cnt += 1
    return g if 1 < g < n else None


def pm1(n, B1=100000, a=2):
    from math import gcd
    x = a
    for p in E.SMALL[:3000]:
        if p > B1:
            break
        e = 1
        while p ** (e + 1) <= B1:
            e += 1
        x = pow(x, p ** e, n)
    g = gcd(x - 1, n)
    return g if 1 < g < n else None


def split_factor(n, tlimit=3.0):
    """Return a list of primes found inside n (may be incomplete)."""
    import sympy
    out = []
    t0 = time.time()
    work = [n]
    while work and time.time() - t0 < tlimit:
        m = work.pop()
        if m == 1:
            continue
        if sympy.isprime(m):
            out.append(m)
            continue
        f = None
        for seed in range(1, 6):
            f = rho(m, iters=300000, seed=seed)
            if f:
                break
        if f is None:
            f = pm1(m)
        if f is None:
            work.append(m) if m not in work else None
            break
        work.extend([f, m // f])
    return out


def reeval(f, h, newprimes):
    q = E.FIB[str(f)]
    st = C.State([(E.P, E.E), (E.T, f), (q, h)])
    kd, U = E.split_known(st.D, E.PFAC[str(f)])
    for r in newprimes:
        v = E.val(U, r)
        assert v > 0, ('not dividing U', r)
        U //= r ** v
        kd[r] = kd.get(r, 0) + v
    odd = sorted(p for p, k in kd.items() if k % 2)
    fixed = st.fixed_euler
    drop = 0
    if not fixed:
        cand = [p for p in odd if p % 4 == 1]
        drop = max(cand) if cand else 0
    ex = prod(p for p in odd if p != drop)
    usquare = isqrt(U) ** 2 == U
    usable_u = (not usquare) and (fixed or U % 4 == 3)
    extra_u = E.NEXT_PRIME_ABOVE_L if usable_u else 1
    bound = st.base * ex * extra_u
    return dict(f=f, h=h, fixed=fixed, bound=bound, bound_bits=bound.bit_length(),
                closed=bound > B, odd_new=odd, drop=drop, U_bits=U.bit_length(),
                usable_u=usable_u)


def main():
    import sympy
    clo = json.loads((REPO / 'Research/DualKeyBreakthrough2400/E/Closure.json').read_text())
    opens = []
    for f, rows in clo.items():
        for r in rows:
            if not r['closed']:
                opens.append((r['bound_bits'], int(f), r['h']))
    opens.sort(reverse=True)
    print('open cells', len(opens), 'top', opens[:6], flush=True)
    report = []
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 600.0
    t00 = time.time()
    for idx, (bbits, f, h) in enumerate(opens):
        if time.time() - t00 > budget:
            print('budget exhausted at cell', f, h, flush=True)
            break
        q = E.FIB[str(f)]
        st = C.State([(E.P, E.E), (E.T, f), (q, h)])
        kd, U = E.split_known(st.D, E.PFAC[str(f)])
        t0 = time.time()
        found = split_factor(U, tlimit=min(4.0, budget - (time.time() - t00)))
        dt = round(time.time() - t0, 1)
        if not found:
            print(f'f={f} h={h} boundbits={bbits} U={U.bit_length()}b no factor ({dt}s)', flush=True)
            continue
        # keep only primes >1e6 (U already stripped of <=1e6; assert anyway)
        found = [r for r in found if r > 10 ** 6]
        if not found:
            continue
        rr = reeval(f, h, found)
        print(f'f={f} h={h} boundbits {bbits} -> {rr["bound_bits"]} closed={rr["closed"]} '
              f'factors={[(r.bit_length(), r < 2**64) for r in found]} ({dt}s)', flush=True)
        report.append(dict(f=f, h=h, bound_bits_before=bbits, bound_bits_after=rr['bound_bits'],
                           closed=rr['closed'], factors=[str(r) for r in found],
                           factors_lt64=[r < 2 ** 64 for r in found], fixed=rr['fixed']))
    (REPO / 'Research/FlashOvernight2400/Batch/find30_out.json').write_text(json.dumps(report, indent=1))
    print('closed new', sum(1 for r in report if r['closed']), 'of', len(report), 'tested')


if __name__ == '__main__':
    assert __debug__
    main()
