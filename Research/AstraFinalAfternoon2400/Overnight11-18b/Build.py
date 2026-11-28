"""Build + test first-fiber forests for (11,18) residual firsts with fully
factored D (bank dump), using the local checkfacts bank as the discovery factor
source.

For each F in {1,2,4,10,22,28}:
  * rows = [(11,18),(t,F)], t = sigma(11^18) = 6115909044841454629;
  * D is completely factored from OvernightEvidenceAudit/bank/factor_dump.json
    (the dumped factorization is adjusted for Compose.sig_odd: for odd F one
    factor 2 is removed, matching sig_odd = sigma/2);
  * roots = all prime factors of D (with their exact D valuations);
  * owners are discovered recursively from the bank: for node z, for every prime
    cyclotomic index d, bank key '<z> <d>' gives factors of Phi_d(z), which are
    activated by the DP only at exponents f with d | f+1; every candidate is
    accepted only after exact integer divisibility into sig_odd(z,f) and a
    primality certificate (deterministic MR <2^64, in-repo Pocklington data, or
    an in-repo ECPP chain);
  * bound = min(Compose.Forest(s,...).lower()[0], PivotCheck.exact_leaf(...)).

Run inside WSL Ubuntu (needs /home/storm/opn bank):
    python3 Build.py
Outputs bounds.json and (for any F with bound > B) packet_candidate.json.
"""
from collections import deque
from functools import cache
from hashlib import sha256
from math import gcd, prod
from pathlib import Path
import gzip
import json
import sys

R = Path('/mnt/e/PerfectNumbers')
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(R / 'Research/AstraFinalAfternoon2400/ElevenThirteen'),
                str(R / 'Research/Session20261126'),
                str(R / 'Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/bank'),
                str(R / 'Research/Nov25/Compose')]
import Compose as C                                     # noqa: E402
from PivotCheck import exact_leaf, floor10              # noqa: E402
import Coverage                                         # noqa: E402
import bank_query as BQ                                 # noqa: E402

B = 10 ** 2400
T = 6115909044841454629
ECPP = R / 'Research/NightOrder/ECPP'
POCK = Coverage.POCK
CAP = 2500
FMAX = 160
DMAX = 223
PRIMES = []
for n in range(2, DMAX + 1):
    if all(n % p for p in PRIMES if p * p <= n):
        PRIMES.append(n)
BANK = BQ.Bank()
DUMP = json.loads((R / 'Research/AstraFinalAfternoon2400/OvernightEvidenceAudit'
                   / 'bank/factor_dump.json').read_text())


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


def bank_factor_map(z):
    """{}: for prime d <= DMAX, the certified primes in key '<z> <d>'."""
    out = {}
    for d in PRIMES:
        fs = BANK.lookup(f'{z} {d}')
        if fs:
            out[d] = [q for q in set(fs) if certified(q)]
    return out


def exponents(z, c):
    """Exponents the DP may charge at node z (ordinary even, Euler 1 mod 4)."""
    fs = []
    if c % 2 == 0:
        f = max(2, c)
        while z ** f < B and f <= FMAX:
            fs.append(f)
            f += 2
    else:
        f = c + 1
        while z ** f < B and f <= FMAX:
            fs.append(f)
            f += 2
    # Euler slot (odd, 1 mod 4); only relevant when no fixed Euler yet, which is
    # true here (both rows have even exponents).
    f = 1
    while z ** f < B and f <= FMAX:
        fs.append(f)
        f += 4
    return sorted(set(fs))


def build(F):
    fib = [x for x in DUMP['keys']['11,18']['fibers'] if x['F'] == F][0]
    facs = [(int(f['f']), f['e'], f['status'], f['in_repo_ecpp'])
            for f in fib['D']['factors']]
    rows = [(11, 18), (T, F)]
    s = C.State(rows)
    assert not s.conflict and s.base <= B
    # adjust dumped D factorization to Compose's sig_odd D
    products = prod(q ** e for q, e, *_ in facs)
    if products == s.D:
        pass
    elif products == 2 * s.D:
        assert any(q == 2 and e == 1 for q, e, *_ in facs)
        facs = [(q, e, st, ec) for q, e, st, ec in facs if q != 2]
        facs = [(q, e, st, ec) for q, e, st, ec in facs]
    else:
        raise SystemExit(f'F={F}: dumped D factorization mismatch '
                         f'({len(str(products))} vs {len(str(s.D))} digits)')
    assert prod(q ** e for q, e, *_ in facs) == s.D, F
    roots = [q for q, e, *_ in facs]
    cdict = {q: e for q, e, *_ in facs}
    assert prod(q ** cdict[q] for q in roots) == s.D
    V = set(roots)
    edges = {}
    queue = deque(roots)
    bankmap = {}
    while queue and len(V) < CAP:
        z = queue.popleft()
        if z in bankmap:
            continue
        bm = bank_factor_map(z)
        bankmap[z] = bm
        # candidate exponents actually reachable in the DP for this node
        hs = {cdict.get(z, 1)}
        for c in (1, 2, 3, 4):
            hs.add(c)
        cand_f = set()
        for c in hs:
            cand_f.update(exponents(z, c))
        for f in sorted(cand_f):
            if z ** f >= B:
                continue
            S = sig_odd(z, f)
            if S == 1:
                continue
            ds = [d for d in divisors_gt1(f + 1) if d in bm]
            for d in ds:
                for q in bm[d]:
                    if q in V or q in s.rows or q in s.bad or q == z:
                        continue
                    if s.D % q == 0:
                        continue
                    if not certified(q):
                        continue
                    edges[q] = z
                    V.add(q)
                    queue.append(q)
    print(f'F={F}: roots {len(roots)}, nodes {len(V)}, owners {len(edges)}',
          flush=True)
    prime = certified
    C.validate_forest(s, roots, list(edges.items()), 75, prime)
    f1 = C.Forest(s, roots, list(edges.items()), 75, record=False).lower()[0]
    f2 = exact_leaf(rows, roots, list(edges.items()), 75)
    bound = min(f1, f2)
    fl = floor10(bound)
    print(f'  floors: Forest {floor10(f1)}, exact_leaf {floor10(f2)}, '
          f'min {fl}; strict>B={bound > B}', flush=True)
    return dict(F=F, roots=roots, owners=[[q, z] for q, z in edges.items()],
                head=75, bound_str=str(bound), floor=fl,
                forest_floor=floor10(f1), leaf_floor=floor10(f2),
                closes=bound > B), s


def main():
    out = {}
    states = {}
    for F in (1, 2, 4, 10, 22, 28):
        rec, s = build(F)
        out[str(F)] = rec
    (HERE / 'bounds.json').write_text(json.dumps(
        {k: {kk: vv for kk, vv in v.items() if kk != 's'} for k, v in out.items()},
        indent=1), encoding='utf-8')
    closing = [F for F, r in out.items() if r['closes']]
    print('closing fibers:', closing, flush=True)
    if closing:
        ecpp = {}
        for F in closing:
            r = out[F]
            for z in (*r['roots'], *(q for q, _ in r['owners'])):
                cert_data(z, ecpp)
        packet = dict(rows={'11:18': {F: dict(roots=out[F]['roots'],
                                             owners=out[F]['owners'],
                                             head=75) for F in closing}},
                      ecpp=ecpp, t=str(T), residuals=[1, 2, 4, 10, 22, 28])
        (HERE / 'packet_candidate.json').write_text(
            json.dumps(packet, sort_keys=True), encoding='utf-8')
        print('wrote packet_candidate.json', flush=True)


if __name__ == '__main__':
    main()
