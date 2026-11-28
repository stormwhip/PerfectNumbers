"""Nested split closure attempt for (11,18) fully-factored fibers.

For a chosen compulsory root z (a prime factor of the completely factored D),
every possible exponent f = v_z(N) is either:
  * inadmissible (parity / Euler / permitted constraints of the framework), or
  * trivially closed because X*z^f >= B (then N >= X*z^f > B), or
  * a child state rows + (z,f) whose compulsory base X'*D' must be bounded by a
    verified forest (roots = the certified part of D', owners discovered from
    the bank where the recurrence charges).
If every admissible f is closed, the whole first fiber is closed (the union over
admissible f is exhaustive).  No key closure is claimed.

Output: split_candidates.json with per-fiber split records and child leaves.
Run in WSL Ubuntu.
"""
from functools import cache
from hashlib import sha256
from math import gcd, prod
from pathlib import Path
import gzip
import json
import sys

sys.set_int_max_str_digits(0)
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
DUMP = json.loads((R / 'Research/AstraFinalAfternoon2400/OvernightEvidenceAudit'
                   / 'bank/factor_dump.json').read_text())
BANK = BQ.Bank()
PRIMES = [n for n in range(2, 20000)
          if all(n % p for p in range(2, int(n ** 0.5) + 1))]
HEAD = 25
MAXITER = 1500
HCAP = 5000
TIME_LIMIT = 1800.0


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


def is_prime_small(n):
    return n > 1 and all(n % p for p in range(2, int(n ** 0.5) + 1))


@cache
def sigma_factors(z, f):
    S = sig_odd(z, f)
    found = {}
    for d in divisors_gt1(f + 1):
        if d > 19995 or not is_prime_small(d):
            continue
        for q in set(BANK.lookup(f'{z} {d}')):
            if q > 2 and S % q == 0 and certified(q):
                e = 0
                t = S
                while t % q == 0:
                    t //= q
                    e += 1
                found[q] = max(found.get(q, 0), e)
    for p in PRIMES[:2500]:
        if S % p == 0:
            e = 0
            t = S
            while t % p == 0:
                t //= p
                e += 1
            if p > 2:
                found[p] = max(found.get(p, 0), e)
        if p * p > S:
            break
    return found


def known_roots_of_Dprime(s, extra_S, banned):
    """Certified prime factors of s.D that we can prove, from the committed D
    factorization of the parent, bank factors of extra_S, and small trial."""
    roots = {}
    D = s.D
    # strip small primes
    t = D
    for p in PRIMES[:2500]:
        if t % p == 0:
            e = 0
            while t % p == 0:
                t //= p
                e += 1
            roots[p] = e
    # bank factors of sigma(z^f) that divide D
    for q in extra_S:
        if q > 2 and D % q == 0 and certified(q):
            e = 0
            while D % (q ** (e + 1)) == 0:
                e += 1
            roots[q] = max(roots.get(q, 0), e)
    return roots


def target_owners(s, roots, head=HEAD, maxiter=MAXITER):
    roots = list(roots)
    V = set(roots)
    edges = {}
    logs = []
    for it in range(maxiter):
        f = C.Forest(s, roots, list(edges.items()), head, record=True)
        b = f.lower()[0]
        logs.append(floor10(b))
        mark = f.lower()[1]
        added = 0
        for (z, ff, _c) in f.witness(mark):
            if ff == 0:
                continue
            for q in sigma_factors(z, ff):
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
    f = C.Forest(s, roots, list(edges.items()), head)
    b = f.lower()[0]
    b2 = exact_leaf(list(s.rows.items()), roots, list(edges.items()), head)
    return min(b, b2), list(edges.items()), logs, b, b2


def child_factors(s2, z, ff):
    """Known certified factors of child D' contributed by sig_odd(z,ff)."""
    S = sig_odd(z, ff)
    facs = sigma_factors(z, ff)
    # also the parent D factors
    return facs


def try_fiber(F):
    import time
    deadline = time.monotonic() + TIME_LIMIT
    fib = [x for x in DUMP['keys']['11,18']['fibers'] if x['F'] == F][0]
    facs = [(int(f['f']), f['e']) for f in fib['D']['factors']]
    s = C.State([(11, 18), (T, F)])
    assert not s.conflict
    if prod(q ** e for q, e in facs) == 2 * s.D:
        facs = [(q, e) for q, e in facs if q != 2]
    assert prod(q ** e for q, e in facs) == s.D
    roots = [q for q, e in facs]
    cdict = {q: e for q, e in facs}
    out = dict(F=F, D_digits=len(str(s.D)), X_digits=len(str(s.X)), splits=[])
    # candidate split roots by size (largest first), exclude small roots
    for z in sorted(roots, key=lambda q: -len(str(q))):
        if len(str(z)) < 20:
            continue
        c = cdict[z]
        # f0 = first f with X*z^f > B ; possible f range
        Xsize = s.X.bit_length()
        zsize = z.bit_length()
        f0 = 1
        while s.X * z ** f0 <= B:
            f0 += 1
        kids = {}
        ok = True
        for ff in range(c, f0):
            if time.monotonic() > deadline:
                print(f'F={F}: time limit at split {len(str(z))}d f={ff}',
                      flush=True)
                out['timeout'] = True
                return out
            if not s.possible(z, ff, c):
                print(f'F={F} split {len(str(z))}d f={ff}: inadmissible',
                      flush=True)
                continue
            rows2 = [(11, 18), (T, F), (z, ff)]
            try:
                s2 = C.State(rows2)
            except Exception as ex:
                print(f'F={F} split {len(str(z))}d f={ff}: state error {ex}',
                      flush=True)
                continue
            if s2.conflict:
                print(f'F={F} split {len(str(z))}d f={ff}: conflict',
                      flush=True)
                continue
            if s2.base > B:
                kids[str(ff)] = 'trivial-base'
                continue
            # known roots: parent D factors (those dividing D') + small trial +
            # bank factors of sigma(z^ff)
            S = sig_odd(z, ff)
            known = {}
            t = s2.D
            for p in PRIMES[:2500]:
                if t % p == 0:
                    e = 0
                    while t % p == 0:
                        t //= p
                        e += 1
                    known[p] = e
            for q, cq in facs:
                if s2.D % q == 0:
                    e = 0
                    while s2.D % (q ** (e + 1)) == 0:
                        e += 1
                    known[q] = max(known.get(q, 0), e)
            for q in sigma_factors(z, ff):
                if q > 2 and s2.D % q == 0:
                    e = 0
                    while s2.D % (q ** (e + 1)) == 0:
                        e += 1
                    known[q] = max(known.get(q, 0), e)
            if t > 1 and t < 2 ** 64 and prime64(t):
                known[t] = 1
            b, owners, logs, b1, b2 = target_owners(s2, known)
            closed = b > B
            kids[str(ff)] = dict(roots=[q for q in known],
                                  owners=[[q, zz] for q, zz in owners],
                                  head=HEAD, floor=floor10(b),
                                  forest_floor=floor10(b1), leaf_floor=floor10(b2),
                                  closes=closed,
                                  unknown_D_digits=len(str(t)),
                                  D_digits=len(str(s2.D)),
                                  history=logs[-5:])
            if not closed:
                ok = False
        out['splits'].append(dict(z=str(z), c=c, f0=f0, closed=ok,
                                  children=kids))
        print(f'F={F} split z({len(str(z))}d) c={c} f0={f0} closed={ok} '
              f'children={ {k: (v if isinstance(v,str) else (v["closes"], v["floor"])) for k,v in kids.items()} }',
              flush=True)
        if ok:
            out['closed'] = True
            out['split'] = out['splits'][-1]
            return out
    out['closed'] = False
    return out


def main():
    res = {}
    for F in (22, 28, 10):
        res[str(F)] = try_fiber(F)
        (HERE / 'split_candidates.json').write_text(json.dumps(res, indent=1),
                                                    encoding='utf-8')
    print('closed fibers:', [F for F, r in res.items() if r.get('closed')])


if __name__ == '__main__':
    main()
