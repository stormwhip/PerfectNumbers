"""For h=12 (and others), locate closed cases whose roots include our D-primes, and measure
the available subtree sizes; evaluate per-root cells in the open state."""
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


def load_packet():
    return json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))


def val(n, q):
    c = 0
    while n % q == 0:
        n //= q
        c += 1
    return c


def main():
    pkt = load_packet()
    cases = pkt['cases']
    fact = json.loads((HERE / 'factorized718.json').read_text(encoding='utf-8'))
    import sympy
    for h in (12, 2, 4, 6, 8):
        s = State([(7, E), (P, h)])
        primes = []
        for q, c in fact[str(h)]['factors']:
            q = int(q)
            if q > 2 and q % 2 and s.D % q == 0 and sympy.isprime(q):
                primes.append(q)
        print('h=%d base_bits=%d primes=%d' % (h, s.base.bit_length(), len(primes)), flush=True)
        for q in primes:
            where = []
            for hc, row in cases.items():
                if q in row['roots']:
                    kids = {}
                    for a, z in row['owners']:
                        kids.setdefault(z, []).append(a)
                    n = 0
                    stack = [q]
                    while stack:
                        z = stack.pop()
                        for c in kids.get(z, ()):
                            n += 1
                            stack.append(c)
                    where.append((int(hc), n + 1))
            print('   prime %d digits: closed-case-subtree %s' % (len(str(q)), where[:8]), flush=True)
        # per-root cell with all closed subtrees that match, computed one prime at a time
        # build per-prime subtree edges from best matching case
        for q in primes:
            best = None
            for hc, row in sorted(cases.items(), key=lambda kv: int(kv[0])):
                if q not in row['roots']:
                    continue
                kids = {}
                for a, z in row['owners']:
                    kids.setdefault(z, []).append(a)
                edges = []
                stack = [q]
                seen = {q}
                while stack:
                    z = stack.pop()
                    for c in kids.get(z, ()):
                        if c in seen:
                            continue
                        seen.add(c)
                        edges.append((c, z))
                        stack.append(c)
                try:
                    ff = FastForest(s, [q], edges, 128)
                    v, mark = ff.lower()
                except Exception:
                    continue
                if best is None or v > best[2]:
                    best = (int(hc), len(edges), v)
            if best:
                print('   prime %d digits: best single-root from h=%d edges=%d cell_bits=%d' % (
                    len(str(q)), best[0], best[1], best[2].bit_length()), flush=True)
            else:
                ff = FastForest(s, [q], [], 128)
                v, mark = ff.lower()
                print('   prime %d digits: no donor; bare cell_bits=%d' % (
                    len(str(q)), v.bit_length()), flush=True)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
