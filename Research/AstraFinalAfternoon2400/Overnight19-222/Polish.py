"""DISCOVERY: greedy polish of a forest bound by union-merging further sealed forests."""
import gzip, json, glob, sys
from math import gcd
sys.path.insert(0, 'Research/Nov25/Compose')
sys.path.insert(0, 'Research/Session20261126')
sys.path.insert(0, 'Research/AstraFinalAfternoon2400/Nineteen')
import Compose as C
from PivotCheck import floor10, exact_leaf

B = 10**2400
T, Rr = 7579985624053, 3705121363
U, V = 3789992812027, 108501737266216818637411
BINDIR = 'Research/AstraFinalAfternoon2400/Overnight19-222/'

book = {}
files = glob.glob('Research/FinalNight2400/Root222/*.json.gz') + \
        glob.glob('Research/AstraFinalAfternoon2400/Nineteen/*.json.gz') + \
        glob.glob('Research/AstraFinalAfternoon2400/Seven/*.json.gz')
allforests = []
for fn in files:
    try:
        d = json.loads(gzip.decompress(open(fn, 'rb').read()))
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    b = d.get('ecpp')
    if isinstance(b, dict):
        for k, v in b.items():
            try:
                kk = int(k)
            except (ValueError, TypeError):
                continue
            if kk >= 2**64:
                book.setdefault(kk, v)
    out = []

    def forests_of(x):
        if isinstance(x, list) and 2 <= len(x) <= 3:
            if isinstance(x[0], list) and isinstance(x[1], list) and x[0] and \
               all(isinstance(q, int) for q in x[0]) and \
               all(isinstance(e, list) and len(e) == 2 for e in x[1]):
                out.append((x[0], [tuple(e) for e in x[1]]))
                return
            for y in x:
                forests_of(y)
        elif isinstance(x, list):
            for y in x:
                forests_of(y)
        elif isinstance(x, dict):
            for y in x.values():
                forests_of(y)
    forests_of(d)
    allforests.extend(out)
print('forests', len(allforests), 'chains', len(book), flush=True)
_vc = {}


def ok_prime(q):
    if q in _vc:
        return _vc[q]
    n = q
    r = True
    if n < 2**64:
        r = bool(C.pc.prime64(n))
    else:
        ch = book.get(n)
        r = bool(ch)
        if r:
            try:
                for step in ch:
                    if step[0] != n:
                        r = False; break
                    n = C.pc.level(*step)
                r = r and bool(C.pc.prime64(n))
            except Exception:
                r = False
    _vc[q] = r
    return r


def small_divs(D, lim=10**6):
    out = set()
    dd = D
    p = 3
    while p < lim:
        if dd % p == 0:
            out.add(p)
            while dd % p == 0:
                dd//=p
        p += 2
    return out


def evaluate(s, rows, roots, edges):
    K = set(roots)
    ed = {a: b for a, b in edges.items() if a not in K}
    V = K | set(ed)
    ed = {a: b for a, b in ed.items() if a in V and b in V}
    if not all(ok_prime(z) and z not in rows and s.D % z == 0 for z in K):
        return None
    if not all(ok_prime(a) and a not in rows and s.D % a and b in V for a, b in ed.items()):
        return None
    if len({a for a in ed}) != len(ed):
        return None
    try:
        C.validate_forest(s, sorted(K), list(ed.items()), 128, ok_prime)
    except Exception:
        return None
    a = C.Forest(s, sorted(K), list(ed.items()), 128).lower()[0]
    return a, K, ed


def main():
    idx = [int(a) for a in ','.join(sys.argv[1:]).split(',') if a]
    merged = json.load(open(BINDIR+'merged_tmp.json'))
    for i in idx:
        prefix = merged[i]['prefix']
        P = tuple(tuple(x) for x in prefix)
        s = C.State(P)
        rows = dict(P)
        sdiv = small_divs(s.D)
        # candidate donor forests adapted to this state (root set intersects small divisors)
        pool = []
        seen = set()
        for K, O in allforests:
            R2 = tuple(sorted(z for z in K if z in sdiv))
            if not R2:
                continue
            key = (R2, tuple(O))
            if key in seen:
                continue
            seen.add(key)
            pool.append((R2, O))
        # start forest
        roots = set(merged[i]['roots'])
        edges = {a: b for a, b in merged[i]['owners']}
        cur = evaluate(s, rows, roots, edges)
        assert cur
        best, roots, edges = cur
        print('start floor', floor10(best), 'roots', len(roots), 'edges', len(edges), flush=True)
        improved = True
        rounds = 0
        while improved and rounds < 6:
            improved = False
            rounds += 1
            order = list(range(len(pool)))
            for j in order:
                R2, O = pool[j]
                nr = set(roots) | set(R2)
                ne = dict(edges)
                for a, b in O:
                    ne.setdefault(a, b)
                res = evaluate(s, rows, nr, ne)
                if res and res[0] > best:
                    best, roots, edges = res
                    improved = True
                    print('  improved floor', floor10(best), 'roots', len(roots), 'edges', len(edges), flush=True)
        b2 = exact_leaf(list(P), sorted(roots), list(edges.items()), 128)
        print('FINAL floor', floor10(best), 'rec2', floor10(b2), 'closed', best > B, flush=True)
        out = json.load(open(BINDIR+'polish_tmp.json')) if __import__('os').path.exists(BINDIR+'polish_tmp.json') else {}
        out[str(P)] = {'prefix': [list(x) for x in P], 'roots': sorted(roots),
                       'owners': [[a, b] for a, b in edges.items()], 'head': 128,
                       'floor': floor10(best), 'floor2': floor10(b2), 'closed': bool(best > B)}
        json.dump(out, open(BINDIR+'polish_tmp.json', 'w'))


if __name__ == '__main__':
    main()
