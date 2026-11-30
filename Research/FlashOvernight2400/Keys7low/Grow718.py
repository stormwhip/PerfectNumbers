"""Grow a forest for one open (7,18) first value (discovery only).

Witness children come from factoring the residual sigma values on the binding path, plus
donor edges filtered by the exact congruence q | sigma_odd(z,f).  Final certification replays
Compose.Forest + exact_leaf.
"""
import gzip
import json
import sys
import time
import urllib.parse
import urllib.request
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
BIG = {}


def bigpools():
    if not BIG:
        BIG['adj'] = json.loads(gzip.decompress((HERE / 'adj718.json.gz').read_bytes()))
        BIG['ecpp'] = json.loads(gzip.decompress((HERE / 'ecpp718.json.gz').read_bytes()))
    return BIG['adj'], BIG['ecpp']


def load_packet():
    return json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))


def factor_any(n, use_net=True, maxdigits=260):
    """Discovery-only factor set; every returned prime is re-checked later in-repo."""
    import sympy
    out = set()
    if n <= 1:
        return out
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73,
              79, 83, 89, 97):
        while n % p == 0:
            n //= p
            out.add(p)
    d = 101
    while d * d <= n and d <= 10 ** 6:
        while n % d == 0:
            n //= d
            out.add(d)
        d += 2
    if n == 1:
        return out
    if sympy.isprime(n):
        out.add(int(n))
        return out
    # small ECM attempt
    try:
        from sympy.ntheory import ecm as _ecm
        res = _ecm(n, B1=11000, B2=110000, max_curve=40, seed=1)
        for f in res:
            f = int(f)
            if 1 < f < n and n % f == 0:
                if sympy.isprime(f):
                    out.add(f)
                nn = n
                while nn % f == 0:
                    nn //= f
                if nn > 1 and sympy.isprime(nn):
                    out.add(int(nn))
                if out:
                    return out
    except Exception:
        pass
    if use_net and len(str(n)) <= maxdigits:
        try:
            url = 'https://factordb.com/api?query=' + urllib.parse.quote(str(n))
            with urllib.request.urlopen(url, timeout=12) as r:
                d = json.loads(r.read())
            for q, e in d.get('factors', []):
                q = int(q)
                if q > 1 and q < n and sympy.isprime(q):
                    out.add(q)
            if out:
                return out
        except Exception:
            pass
    return out


def is_prime_ok(q, ecpp):
    import sympy
    if q < 2 ** 64:
        return sympy.isprime(q)
    return str(q) in ecpp


def divides_sigma(q, z, f):
    if q == 2 or q == z:
        return False
    if (z - 1) % q == 0:
        return True
    return pow(z % q, f + 1, q) == 1


def start_forest(h):
    s = State([(7, E), (P, h)])
    fact = json.loads((HERE / 'factorized718.json').read_text(encoding='utf-8'))
    import sympy
    primes = []
    for q, c in fact[str(h)]['factors']:
        q = int(q)
        if q > 2 and q % 2 and s.D % q == 0 and sympy.isprime(q):
            primes.append(q)
    pkt = load_packet()
    cases = pkt['cases']
    kids_map = {}
    for hc, row in cases.items():
        kids = {}
        for a, z in row['owners']:
            kids.setdefault(z, []).append(a)
        kids_map[hc] = kids
    # use the best case bundle for speed: the case containing most of our primes
    best = None
    for hc, row in cases.items():
        rr = [q for q in primes if q in row['roots']]
        if not rr:
            continue
        kids = kids_map[hc]
        owners, seen = {}, set(rr)
        stack = list(rr)
        ok = True
        while stack:
            z = stack.pop()
            for c in kids.get(z, ()):
                if c in seen:
                    continue
                seen.add(c)
                if c in owners:
                    ok = False
                owners[c] = z
                stack.append(c)
        if not ok:
            continue
        cand = (len(rr), -len(owners), int(hc), rr, owners)
        if best is None or cand > best:
            best = cand
    _, _, hc, roots, owners = best
    return s, roots, dict(owners), hc


def grows(h, max_rounds=25, head=128, use_net=True, max_cv_digits=260):
    t0 = time.time()
    s, roots, owners, hc = start_forest(h)
    ff = FastForest(s, roots, list(owners.items()), head, record=True)
    v, mark = ff.lower()
    adj, ecpp = bigpools()
    print('START h=%d case=%s roots=%d owners=%d bits=%d floor=%d gap_bits=%d' % (
        h, hc, len(roots), len(owners), v.bit_length(), floor10(v), B.bit_length() - v.bit_length()),
        flush=True)
    added = 0
    for rnd in range(max_rounds):
        if v > B:
            print('CLOSED h=%d bits=%d floor=%d added=%d sec=%.1f' % (
                h, v.bit_length(), floor10(v), added, time.time() - t0), flush=True)
            return v, roots, owners, True
        wit = list(ff.witness(mark))
        cand = {}
        for z, f, Cv in wit:
            if Cv <= 1:
                continue
            fac = factor_any(Cv, use_net, max_cv_digits) if Cv.bit_length() <= 900 else set()
            for q in fac:
                if q in ff.V or q in s.rows or q in s.bad or s.D % q == 0:
                    continue
                if not is_prime_ok(q, ecpp):
                    continue
                if not divides_sigma(q, z, f):
                    continue
                cand.setdefault(q, z)
            if use_net:
                for q in adj.get(str(z), ()):
                    q = int(q)
                    if q in ff.V or q in s.rows or q in s.bad or s.D % q == 0:
                        continue
                    if not is_prime_ok(q, ecpp):
                        continue
                    if divides_sigma(q, z, f):
                        cand.setdefault(q, z)
        new = [(q, z) for q, z in cand.items() if q not in ff.V]
        for q, z in new:
            ff.add_owner(q, z)
            owners[q] = z
        added += len(new)
        v, mark = ff.lower()
        print(' ROUND %d bits=%d floor=%d gap=%d new=%d tot_owners=%d sec=%.1f' % (
            rnd, v.bit_length(), floor10(v), B.bit_length() - v.bit_length(), len(new),
            len(owners), time.time() - t0), flush=True)
        if not new:
            print('STUCK h=%d bits=%d owners=%d' % (h, v.bit_length(), len(owners)), flush=True)
            return v, roots, owners, False
    return v, roots, owners, v > B


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    a = [int(x) for x in sys.argv[1:]]
    for h in a or [8]:
        grows(h)
