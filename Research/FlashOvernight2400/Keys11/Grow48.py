"""Grow a forest for one residual (11,48) 3-row cell (discovery only).

Witness children come from:
  (a) factorization of stripped sigma residuals (factordb / small trial division),
  (b) donor edges of the big root-11 pool attached to witness nodes, filtered by the
      exact congruence q | sigma(z^f)  <=>  z^(f+1) = 1 (mod q)  (or q | z-1).
Final certification re-runs the frozen Compose.Forest / exact_leaf recurrences.
"""
import sys, json, gzip, time
from pathlib import Path
from functools import cache
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import Cell48
from Cell48 import C, T, B, K
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight31Two'))
from FastForest import FastForest

_big = None
_smallprimes = None


def bigpool():
    global _big
    if _big is None:
        d = json.loads(gzip.decompress((H / 'pool11.json.gz').read_bytes()))
        adj = {}
        for q, z in d['edges']:
            adj.setdefault(z, []).append(q)
        _big = (adj, d['ecpp'])
    return _big


def trial(n, lim=100000):
    out = set()
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        while n % p == 0:
            n //= p
            out.add(p)
    d = 41
    while d * d <= n and d <= lim:
        while n % d == 0:
            n //= d
            out.add(d)
        d += 2
    return out, n


def factor_db(n):
    import urllib.request
    try:
        r = urllib.request.urlopen('https://factordb.com/api?query=' + str(n), timeout=12)
        d = json.loads(r.read())
        fs = [int(q) for q, e in d.get('factors', [])]
        return fs, d.get('status')
    except Exception:
        return [], 'ERR'


def factor_any(n, use_net=True):
    """Verified-prime-factor discovery set; bounded time."""
    if n <= 1:
        return set()
    out, rem = trial(n)
    if rem == 1:
        return out
    import sympy
    if sympy.isprime(rem):
        out.add(int(rem))
        return out
    if use_net:
        fs, st = factor_db(rem)
        for q in fs:
            if sympy.isprime(q):
                out.add(q)
        # recurse once on an unfactored composite cofactor if db gave partial info
        if st in ('CF', 'C') and fs:
            prod_ = 1
            for q in fs:
                while rem % q == 0:
                    rem //= q
                    prod_ *= q
            if rem > 1 and len(str(rem)) <= 120 and sympy.isprime(rem):
                out.add(int(rem))
        return out
    return out


@cache
def pack_ecpp_keys():
    SLIM = H.parents[1] / 'UnifiedEvening2400/B/Slim'
    keys = set()
    for p in sorted(SLIM.glob('F*.json.gz')):
        d = json.load(gzip.open(p))
        keys.update(str(k) for k in d.get('ecpp', {}))
    return keys


def divides_sigma(q, z, f):
    if q == 2:
        return False
    if (z - 1) % q == 0:
        return True
    return pow(z % q, f + 1, q) == 1


def grows(f, h, max_rounds=30, head=96, use_big=True, factor_res=True, use_net=True):
    t0 = time.time()
    P = [(11, 48), (T, f), (K[f], h)]
    s, roots, edges, head = Cell48.graft(P, head=head)
    ff = FastForest(s, roots, edges, head, record=True)
    v, mark = ff.lower()
    print('START', f, h, 'floor', len(str(v)) - 1, 'gap', 2400 - len(str(v)) + 1,
          'roots', len(roots), 'edges', len(edges), 'sec', round(time.time() - t0, 1), flush=True)
    adj_big, ecpp_big = bigpool() if use_big else ({}, {})
    pkeys = pack_ecpp_keys()
    added = []
    bestv = v
    bestedges = list(edges)
    (H / 'Work').mkdir(exist_ok=True)
    workp = H / 'Work' / f'grow_{f}_{h}.json'
    for rnd in range(max_rounds):
        if v > B:
            print('CLOSED', f, h, 'floor', len(str(v)) - 1, 'rounds', rnd, 'added', len(added),
                  'sec', round(time.time() - t0, 1), flush=True)
            return v, roots, edges + added, added, True
        wit = list(ff.witness(mark))
        cand = {}
        for z, fe, Cv in wit:
            if Cv <= 1:
                continue
            S = None
            fac = factor_any(Cv, use_net) if factor_res else set()
            for q in fac:
                if q in ff.V or q in s.rows or q in s.bad or s.D % q == 0:
                    continue
                if not (q < 2 ** 64 and C.pc.prime64(q)):
                    continue
                if S is None:
                    S = C.sig_odd(z, fe)
                if S % q == 0:
                    cand.setdefault(q, z)
            if use_big and z in adj_big:
                for q in adj_big[z]:
                    if q in ff.V or q in s.rows or q in s.bad or s.D % q == 0:
                        continue
                    if q >= 2 ** 64 and str(q) not in ecpp_big and str(q) not in pkeys:
                        continue
                    if q < 2 ** 64 and not C.pc.prime64(q):
                        continue
                    if divides_sigma(q, z, fe):
                        cand.setdefault(q, z)
        new = []
        for q, z in cand.items():
            if q not in ff.V:
                new.append((q, z))
        for q, z in new:
            ff.add_owner(q, z)
        added += new
        v, mark = ff.lower()
        if v > bestv:
            bestv = v
            workp.write_text(json.dumps(
                {'f': f, 'h': h, 'floor': len(str(v)) - 1, 'roots': roots,
                 'owners': [[q, z] for q, z in ff.owners.items()], 'head': head},
                separators=(',', ':')) + '\n')
        print(' ROUND', rnd, 'floor', len(str(v)) - 1, 'gap', 2400 - len(str(v)) + 1,
              'wit', len(wit), 'cand', len(cand), 'added', len(new), 'tot', len(added),
              'sec', round(time.time() - t0, 1), flush=True)
        if v > B:
            print('CLOSED', f, h, 'floor', len(str(v)) - 1, 'rounds', rnd + 1,
                  'added', len(added), 'sec', round(time.time() - t0, 1), flush=True)
            return v, roots, list(ff.owners.items()), added, True
        if not new:
            print('STUCK', f, h, 'floor', len(str(v)) - 1,
                  'sec', round(time.time() - t0, 1), flush=True)
            return v, roots, list(ff.owners.items()), added, False
    print('END', f, h, 'floor', len(str(v)) - 1, 'closed', v > B, flush=True)
    return v, roots, list(ff.owners.items()), added, v > B


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    a = sys.argv[1:]
    f, h = int(a[0]), int(a[1])
    mr = int(a[2]) if len(a) > 2 else 30
    hd = int(a[3]) if len(a) > 3 else 96
    grows(f, h, max_rounds=mr, head=hd)
