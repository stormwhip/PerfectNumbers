"""Independent checker for every high single-axis row removed by reserve denominator f.
Port of the frozen Research/DualKeyBreakthrough2400/V/Axis31.py fifth-power head check,
reading certs/AxisReserve<f>.json.

Usage: python -I -S -B -X int_max_str_digits=0 AxisCheck.py <f>
"""
from pathlib import Path
from math import gcd, isqrt
import json, sys

v = Path(__file__).resolve().parent
old = v.parents[1] / 'Conserved2400' / 'D'
sys.path.insert(0, str(old))
from Summary import banks, getk

P, S = 31, 3229
B = 10 ** 2400
X = P ** 268 * S ** 102
Y = X // S
D = ((P ** 269 - 1) // 30 // S) * ((S ** 103 - 1) // 3228)
sm = [r for r in range(3, 2000, 2) if all(r % j for j in range(2, isqrt(r) + 1))]
gs = banks(39, 20)


def run(t, h, z, cap, f=20, five=True, nine=True):
    E = f * 20 // gcd(f, 20)
    m = t ** h
    Q = 2 * m - 1
    assert Q > 10 ** 8
    left = (X * 10 ** 42) ** E * (Y // m) ** (39 * E // 20)
    U = lambda k: (1 << ((getk(gs, 268 - h * (t == P) - k * (z == P), 101 - h * (t == S) - k * (z == S)) + 15) // 16)) ** (E // 20)
    if nine:
        assert left * D ** (E // f) * Q ** (9 * (f - 1) * (E // f) - 39 * E // 20) > B ** E * U(0) * (10 * z * z) ** (39 * E // 20)
    if not five:
        return 0
    rr = next(i for i in range(2, z) if (i * i + i + 1) % z == 0)
    w = 1
    ct = 0
    for k in range(cap + 1):
        if k:
            if k > 1:
                rr = pow(rr, z, w * z)
            w *= z
            assert (rr * rr + rr + 1) % w == 0
        rs = {rr % w, (-rr) % w, (rr * rr) % w, (-rr * rr) % w}
        coef = (X * 10 ** 42) ** E * (Y // (m * w)) ** (39 * E // 20) * D ** (E // f)
        bound = B ** E * U(k)
        for r in rs:
            q = r + w * ((Q - r) * pow(w, -1, 4 * m) % (4 * m))
            q += max(0, (Q - q + 4 * m * w - 1) // (4 * m * w)) * 4 * m * w
            while coef * q ** (5 * (f - 1) * (E // f)) <= bound:
                ct += 1
                n = (q + 1) // (2 * m)
                assert (gcd(n, 7 * 11 * 19 * t * z) > 1 or (D % q and coef * q ** (5 * E) > bound)
                        or any(q % d == 0 for d in sm) or pow(2, q - 1, q) != 1
                        or any((q ** 6 - 1) // (q - 1) % d == 0 for d in (7, 11, 19)))
                q += 4 * m * w
    print('axis', t, h, 'checked fifth-power subthreshold heads', ct, flush=True)
    return ct


def main():
    assert __debug__
    f = int(sys.argv[1])
    d = json.loads((v / 'certs' / f'AxisReserve{f}.json').read_bytes())['rows']
    hist = json.loads((v.parents[1] / 'DualKeyBreakthrough2400' / 'Theory' / 'AxisReserve12.json').read_bytes())['rows']
    total = 0
    for t, z, c in [(P, S, 101), (S, P, 268)]:
        for h, flags in d[str(t)].items():
            prev = hist[str(t)].get(h)
            if prev is not None and list(prev) == list(flags):
                continue
            if flags[0] or flags[1]:
                total += run(t, int(h), z, c, f, bool(flags[0]), bool(flags[1]))
    print('axis denominator', f, 'removed rows independently rederived, fifth-power heads', total, flush=True)


if __name__ == '__main__':
    main()
