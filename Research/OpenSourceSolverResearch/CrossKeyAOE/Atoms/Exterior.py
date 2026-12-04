"""Cold replay of conditional exterior, linear Euler/emitter bounds."""
import argparse
import json
from math import gcd, isqrt, lcm
from pathlib import Path
import sys
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Kernel import jacobi
from Check import prime64, require, load

CASES = ((7, 738), (7, 808), (13, 612), (13, 618), (31, 456), (31, 466))
LIMIT = 200_000_000
DIGITS = 2400


def audit(p, e, limit):
    require((p, e) in CASES and type(limit) is int and 2 <= limit <= LIMIT, 'outside pilot scope')
    ell = e+1
    require(e % 2 == 0 and prime64(p) and prime64(ell), 'expected prime index on an ordinary row')
    a = (p**ell - 1)//(p-1)
    require(a % 2 and gcd(a, p) == 1 and isqrt(a)**2 != a, 'failed odd/coprime/nonsquare guard')
    # The only potentially ramified prime is ell. Account for it without
    # applying the order or Jacobi screen to it.
    hits = [ell] if ell <= limit and a % ell == 0 else []
    step = lcm(2*ell, 4*p)
    residues = [r for r in range(1, step, 2*ell) if jacobi(p, r) == 1]
    presieve = tuple(q for q in range(3, 100, 2) if prime64(q) and gcd(q, step) == 1)
    raw = max(0, (limit-1)//(2*ell))
    qr_count = modular = 0
    for r in residues:
        k0 = 1 if r == 1 else 0
        stop = (limit-r)//step + 1
        if stop <= k0:
            continue
        qr_count += stop-k0
        # Proper multiples only; if q itself occurs it is left to the test.
        flags = bytearray(b'\1')*(stop-k0)
        for q in presieve:
            k = (-r*pow(step, -1, q)-k0) % q
            if r+step*(k+k0) == q:
                k += q
            if k < len(flags):
                flags[k::q] = bytes(1+(len(flags)-1-k)//q)
        for k, good in enumerate(flags, start=k0):
            if good:
                candidate = r+step*k
                modular += 1
                if pow(p, ell, candidate) == 1 and a % candidate == 0 and prime64(candidate):
                    hits.append(candidate)
    rough = min(hits, default=limit+1)
    # Strict inequality 2*p^e*A*rough*q^2 < 3*B; all operands are integers.
    den = 2*p**e*a*rough
    q_max = isqrt((3*10**DIGITS-1)//den)
    s, power = 0, 1
    while 2*power*p-1 <= q_max:
        s += 1
        power *= p
    return dict(p=p, e=e, ell=ell, limit=limit, rough=rough, hits=sorted(hits), raw=raw,
                qr_count=qr_count, modular=modular, q_max=str(q_max), s_max=s)


def compute():
    return dict(schema='AOE-EXTERIOR-1', digits=DIGITS,
                rows=[audit(p, e, LIMIT) for p, e in CASES])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    path = Path(__file__).with_name('Exterior.json')
    start, cpu = perf_counter(), process_time()
    facts = compute()
    if args.write:
        path.write_bytes((json.dumps(facts, indent=2)+'\n').encode('ascii'))
    else:
        require(facts == load(path), 'exterior receipt mismatch')
    print(json.dumps(dict(rows=[{k: v for k, v in r.items() if k != 'q_max'} for r in facts['rows']],
                          bytes=path.stat().st_size, wall_seconds=perf_counter()-start,
                          cpu_seconds=process_time()-cpu)))
