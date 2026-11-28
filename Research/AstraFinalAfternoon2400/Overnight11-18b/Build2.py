"""Iterative targeted forest builder: grow owners exactly where the recurrence
charges, using the local checkfacts bank as discovery source.

For each fully-factored (11,18) first fiber F in {1,2,4,10,22,28}:
  roots = prime factors of the complete D factorization (bank dump);
  repeat:
    run Compose.Forest(...).lower() with record=True and walk the witness;
    for every charged cell (z,f) compute sig_odd(z,f) and add every certified
    prime divisor found in the bank key 'z d' (d | f+1) or by small trial
    division as a new owner of z (validated by exact divisibility);
    stop when the exact bound m = min(Forest.lower, exact_leaf) exceeds B, or no
    new owners appear.
Run in WSL Ubuntu.  Outputs bounds_iter.json and packet_candidate.json.
"""
from collections import defaultdict
from functools import cache
from hashlib import sha256
from math import gcd, prod
from pathlib import Path
import gzip
import json
import sys

R = Path('/mnt/e/PerfectNumbers')
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(R / 'Research/Nov25/Compose'),
                str(R / 'Research/Session20261126'),
                str(R / 'Research/AstraFinalAfternoon2400/ElevenThirteen'),
                str(R / 'Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/bank')]
import Compose as C                                     # noqa: E402
from PivotCheck import exact_leaf, floor10              # noqa: E402
import Coverage                                         # noqa: E402
import bank_query as BQ                                 # noqa: E402

B = 10 ** 2400
T = 6115909044841454629
ECPP = R / 'Research/NightOrder/ECPP'
POCK = Coverage.POCK
HCAP = 2600
ITERS = 80
DUMP = json.loads((R / 'Research/AstraFinalAfternoon2400/OvernightEvidenceAudit'
                   / 'bank/factor_dump.json').read_text())
BANK = BQ.Bank()
PRIMES = []
for n in range(2, 5000):
    if all(n % p for p in PRIMES if p * p <= n):
        PRIMES.append(n)


def prime64(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        v = pow(a, d, n)
        if v in (1, n - 1):
            continue
        for _ in range(s - 1):
            v = v * v % n
            if v == n - 1:
                break
        else:
            return False
    return True


def ecpp_steps(z):
    path = ECPP / (sha256(str(z).encode()).hexdigest()[:24] + '.json.gz')
    if not path.is_file():
        return None
    return json.loads(gzip.decompress(path.read_bytes()))


@cache
def certified(z):
    if z < 2 ** 64:
        return prime64(z)
    steps = ecpp_steps(z)
    if steps is not None:
        q = z
        for step in steps:
            if step[0] != q:
                return False
            q = C.pc.level(*step)
        return prime64(q)
    if z in POCK:
        q = z
        fs = POCK[z]
        f = prod(fs)
        if not (f * f > q and (q - 1) % f == 0 and pow(2, q - 1, q) == 1):
            return False
        return all(certified(x) and gcd(pow(2, (q - 1) // x, q) - 1, q) == 1
                   for x in fs)
    return False


def cert_data(z, out):
    if z < 2 ** 64 or z in POCK:
        return
    steps = ecpp_steps(z)
    if steps is not None:
        out[str(z)] = steps


def sig_odd(z, f):
    s = (z ** (f + 1) - 1) // (z - 1)
    return s // 2 if f % 2 else s


def divisors_gt1(n):
    out = {n}
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            out.add(d)
            out.add(n // d)
    return sorted(x for x in out if x > 1)


def factor_small(S, limit=3000):
    out = {}
    for p in PRIMES[:limit]:
        if S % p == 0:
            e = 0
            while S % p == 0:
                S //= p
                e += 1
            out[p] = e
        if p * p > S:
            break
    return out


@cache
def sigma_factors(z, f):
    """Certified prime divisors of sig_odd(z,f) found from the bank + trial."""
    S = sig_odd(z, f)
    found = {}
    for d in divisors_gt1(f + 1):
        if d > 4980 or not all(d % p for p in PRIMES if p * p <= d):
            continue
        for q in set(BANK.lookup(f'{z} {d}')):
            if q > 2 and S % q == 0 and certified(q):
                found[q] = max(found.get(q, 0), _val(S, q))
    for q, e in factor_small(S).items():
        if q > 2 and certified(q):
            found[q] = max(found.get(q, 0), e)
    return found


def _val(n, q):
    e = 0
    while n % q == 0:
        n //= q
        e += 1
    return e


def run(F):
    fib = [x for x in DUMP['keys']['11,18']['fibers'] if x['F'] == F][0]
    facs = [(int(f['f']), f['e']) for f in fib['D']['factors']]
    rows = [(11, 18), (T, F)]
    s = C.State(rows)
    assert not s.conflict and s.base <= B
    if prod(q ** e for q, e in facs) == 2 * s.D:
        facs = [(q, e) for q, e in facs if q != 2]
    assert prod(q ** e for q, e in facs) == s.D
    roots = [q for q, e in facs]
    cdict = {q: e for q, e in facs}
    V = set(roots)
    edges = {}
    hist = []
    for it in range(ITERS):
        forest = C.Forest(s, roots, list(edges.items()), 75, record=True)
        b = forest.lower()[0]
        b2 = exact_leaf(rows, roots, list(edges.items()), 75)
        m = min(b, b2)
        hist.append((it, len(edges), floor10(m)))
        print(f'  F={F} it={it} owners={len(edges)} floor={floor10(m)}', flush=True)
        if m > B:
            return dict(F=F, roots=roots, owners=[[q, z] for q, z in edges.items()],
                        head=75, floor=floor10(m), forest_floor=floor10(b),
                        leaf_floor=floor10(b2), closes=True, iterations=it,
                        history=hist), s
        mark = forest.lower()[1]
        cells = list(forest.witness(mark))
        added = 0
        for (z, f, _c) in cells:
            if f == 0:
                continue
            for q in sigma_factors(z, f):
                if q in V or q in s.rows or q in s.bad or s.D % q == 0:
                    continue
                if not certified(q):
                    continue
                edges[q] = z
                V.add(q)
                added += 1
                if len(edges) > HCAP:
                    break
            if len(edges) > HCAP:
                break
        if not added:
            break
    forest = C.Forest(s, roots, list(edges.items()), 75)
    b = forest.lower()[0]
    b2 = exact_leaf(rows, roots, list(edges.items()), 75)
    m = min(b, b2)
    return dict(F=F, roots=roots, owners=[[q, z] for q, z in edges.items()],
                head=75, floor=floor10(m), forest_floor=floor10(b),
                leaf_floor=floor10(b2), closes=m > B, iterations=len(hist),
                history=hist), s


def main():
    out = {}
    for F in (1, 2, 4, 10, 22, 28):
        rec, s = run(F)
        out[str(F)] = rec
        (HERE / 'packet_candidate.json').write_text(json.dumps(
            dict(rows={'11:18': {str(F): dict(roots=rec['roots'],
                                             owners=rec['owners'], head=75)}},
                 ecpp={}, t=str(T)), sort_keys=True), encoding='utf-8')
    (HERE / 'bounds_iter.json').write_text(json.dumps(out, indent=1),
                                           encoding='utf-8')
    closing = [F for F, r in out.items() if r['closes']]
    print('closing:', closing, flush=True)
    for F in closing:
        rec = out[F]
        ecpp = {}
        for z in (*rec['roots'], *(q for q, _ in rec['owners'])):
            cert_data(z, ecpp)
        rec['ecpp'] = ecpp
    (HERE / 'bounds_iter.json').write_text(json.dumps(out, indent=1),
                                           encoding='utf-8')
    if closing:
        packet = dict(rows={'11:18': {F: dict(roots=out[F]['roots'],
                                             owners=out[F]['owners'], head=75)
                                      for F in closing}},
                      ecpp={}, t=str(T),
                      residuals=[1, 2, 4, 10, 22, 28])
        for F in closing:
            packet['ecpp'].update(out[F]['ecpp'])
        (HERE / 'packet_candidate.json').write_text(
            json.dumps(packet, sort_keys=True), encoding='utf-8')
        print('wrote packet_candidate.json with', closing, flush=True)


if __name__ == '__main__':
    main()
