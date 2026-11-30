"""Emitter-order necessary condition for the E3 (alpha=1, external Euler) branches of (3,856).

Input: the two frozen certificates of Research/AstraFinalAfternoon2400/Overnight3856.
For every survivor (m,s) with q = 2*m*3**s - 1 (prime, external Euler candidate) the frozen
E3 theory says the ordinary component that emits q is *primitive*:
    ord_q(r) = f+1 =: d,   f even, d odd, 3 does not divide d, d | q-1.
Moreover r >= 5 (r is an odd prime divisor of N, r != 3, q) and r^(d-1) = r^f <= B/(3^856 * q),
so d <= 1 + floor(log_5(B/(3^856 q))).  If the emitter base divides A = sigma(3^856) (the
"interior source" role) then r >= R = 100097600002, giving the sharper d <= 1+floor(log_R(...)).

Output (stdlib only, exact integers):
  * per survivor: number of admissible orders d for the exterior role (all roles start from this
    set) and for the interior role;
  * survivors with an EMPTY exterior set are fully excluded as Euler-prime branches;
  * survivors with an empty interior set lose the interior-source subcase only.
No primality of q is assumed here (the frozen certificate already proves it where listed).
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CERT = ROOT / 'Research/AstraFinalAfternoon2400/Overnight3856'
B = 10 ** 2400
E = 856
X = 3 ** E
R = 100097600002  # every prime factor of A = sigma(3^856) is >= R (frozen Range.cpp)


def floorlog(n, base):
    """largest e >= 0 with base**e <= n (n >= 1)."""
    if n < 1:
        raise ValueError(n)
    e = 0
    p = 1
    while p * base <= n:
        p *= base
        e += 1
    return e


def load_survivors():
    out = []
    req = json.loads((CERT / 'CertificateM1M5M17.json').read_text(encoding='utf-8'))
    for row in req['survivors']:
        out.append((row['m'], row['s'], 'required'))
    opt = json.loads((CERT / 'CertificateMLe1001.json').read_text(encoding='utf-8'))
    for row in opt['survivors']:
        out.append((row['m'], row['s'], 'optional'))
    return out


def classify(m, s):
    q = 2 * m * 3 ** s - 1
    cap = B // (X * q)              # r^(d-1) <= cap
    dmax_ext = 1 + floorlog(cap, 5)
    dmax_int = 1 + floorlog(cap, R)
    dmax_int = min(dmax_int, dmax_ext)
    qm1 = q - 1
    ds_ext = []
    ds_int = []
    d = 3
    while d <= dmax_ext:
        if d % 3 and qm1 % d == 0:
            ds_ext.append(d)
            if d <= dmax_int:
                ds_int.append(d)
        d += 2
    return q, dmax_ext, dmax_int, ds_ext, ds_int


def main():
    surv = load_survivors()
    rows = []
    full_excluded = []
    interior_excluded = []
    for m, s, scope in sorted(surv):
        q, de, di, dext, dint = classify(m, s)
        assert q == 2 * m * 3 ** s - 1 and q % 4 == 1
        row = {'m': m, 's': s, 'scope': scope, 'q_digits': len(str(q)),
               'd_max_exterior': de, 'd_max_interior': di,
               'admissible_orders_exterior': dext,
               'admissible_orders_interior': dint}
        rows.append(row)
        if not dext:
            full_excluded.append(row)
        elif not dint:
            interior_excluded.append(row)
    print('survivors total', len(rows))
    print('fully excluded by empty exterior order set', len(full_excluded))
    print('interior-source subcase excluded (nonempty exterior)', len(interior_excluded))
    print('remaining open (both roles nonempty)', len(rows) - len(full_excluded) - len(interior_excluded))
    for row in full_excluded:
        print('  FULL-EXCLUDED (m,s)=', (row['m'], row['s']), 'qdigits', row['q_digits'])
    print('required survivor (17,827):',
          json.dumps([r for r in rows if (r['m'], r['s']) == (17, 827)][0]))
    cert = {'statement': 'emitter-order necessary condition applied to frozen E3 (3,856) survivors',
            'inputs': {'CertificateM1M5M17.json': True, 'CertificateMLe1001.json': True},
            'B': '10**2400', 'X': '3**856', 'R': R,
            'counts': {'survivors': len(rows), 'fully_excluded': len(full_excluded),
                       'interior_excluded': len(interior_excluded),
                       'open': len(rows) - len(full_excluded) - len(interior_excluded)},
            'full_excluded': [{'m': r['m'], 's': r['s'], 'scope': r['scope']} for r in full_excluded],
            'interior_excluded': [{'m': r['m'], 's': r['s'], 'scope': r['scope']} for r in interior_excluded],
            'rows': rows}
    (HERE / 'certs').mkdir(exist_ok=True)
    (HERE / 'certs' / 'Emitter856.json').write_text(
        json.dumps(cert, separators=(',', ':')), encoding='utf-8')
    print('wrote certs/Emitter856.json')


if __name__ == '__main__':
    main()
