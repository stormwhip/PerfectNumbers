"""Transplant scan: reuse frozen closed-case forests whose roots divide the open D(h)."""
import gzip
import json
import sys
from math import gcd
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'Session20261126'))
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Overnight31Two'))
sys.path.insert(0, str(R / 'Nov25/Compose'))
from Compose import State  # noqa: E402
from FastForest import FastForest  # noqa: E402
from PivotCheck import floor10, B  # noqa: E402

E, P = 18, 4534166740403
OPEN = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]


def load_packet():
    return json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))


def sig(z, h):
    return (z ** (h + 1) - 1) // (z - 1)


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def state(h):
    return State([(7, E), (P, h)])


def prime_factors(h):
    data = json.loads((HERE / 'factoring718.json').read_text(encoding='utf-8'))
    import sympy
    out = set()
    for q, a in data[str(h)]['factors']:
        q = int(q)
        if q > 2 and q % 2 and sympy.isprime(q):
            out.add(q)
    return out


def main():
    pkt = load_packet()
    cases = pkt['cases']
    for h in OPEN:
        s = state(h)
        pf = prime_factors(h)
        best = None
        rows = []
        for hc, row in cases.items():
            roots = row['roots']
            if not all(q in pf or s.D % q == 0 for q in roots):
                continue
            if not all(s.D % q == 0 for q in roots):
                continue
            owners = [tuple(e) for e in row['owners']]
            try:
                ff = FastForest(s, roots, owners, row['head'])
                v, mark = ff.lower()
            except Exception as ex:
                continue
            rows.append((int(hc), len(roots), len(owners), v))
        rows.sort(key=lambda z: -z[3])
        print('h=%2d  Dprime=%2d  transplant candidates=%d' % (h, len(pf), len(rows)), flush=True)
        for hc, nr, no, v in rows[:6]:
            print('    from closed h=%2d roots=%2d owners=%4d bound_bits=%5d floor=%d >B=%s' % (
                hc, nr, no, v.bit_length(), floor10(v), v > B), flush=True)
        # union of all candidate cases (first-owner-wins, non-conflicting)
        owners = {}
        roots = set()
        for hc, nr, no, v in sorted(rows, key=lambda z: -z[3]):
            row = cases[str(hc)]
            for q in row['roots']:
                if s.D % q == 0:
                    roots.add(q)
            for q, z in row['owners']:
                if q not in owners and q not in roots:
                    owners[q] = z
        # prune edges whose parent not in roots|owners
        V = set(roots) | set(owners)
        owners = {q: z for q, z in owners.items() if z in V}
        V = set(roots) | set(owners)
        if roots:
            try:
                ff = FastForest(s, sorted(roots), list(owners.items()), 128)
                v, mark = ff.lower()
                print('    UNION roots=%d owners=%d bound_bits=%d floor=%d >B=%s' % (
                    len(roots), len(owners), v.bit_length(), floor10(v), v > B), flush=True)
            except Exception as ex:
                print('    union failed', type(ex).__name__, ex, flush=True)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
