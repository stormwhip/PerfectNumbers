"""DISCOVERY: merge candidate forests (donor-extended / fresh-chain / donors) and re-evaluate."""
import gzip, json, sys, glob
from math import gcd
sys.path.insert(0, 'Research/Nov25/Compose')
sys.path.insert(0, 'Research/Session20261126')
import Compose as C
from PivotCheck import floor10, exact_leaf

B = 10**2400
T, Rr = 7579985624053, 3705121363
U, V = 3789992812027, 108501737266216818637411
BINDIR = 'Research/AstraFinalAfternoon2400/Overnight19-222/'

book = {}
for fn in glob.glob('Research/FinalNight2400/Root222/*.json.gz') + glob.glob('Research/AstraFinalAfternoon2400/Nineteen/*.json.gz'):
    try:
        d = json.loads(gzip.decompress(open(fn, 'rb').read()))
    except Exception:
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


def ok_prime(q):
    n = q
    if n < 2**64:
        return C.pc.prime64(n)
    ch = book.get(n)
    if not ch:
        return False
    try:
        for step in ch:
            if step[0] != n:
                return False
            n = C.pc.level(*step)
        return bool(C.pc.prime64(n))
    except Exception:
        return False


def state(prefix):
    P = tuple(tuple(x) for x in prefix)
    return P, C.State(P)


def merge_and_eval(prefix, forests):
    P, s = state(prefix)
    rows = dict(P)
    roots = set(); ed = {}
    for f in forests:
        roots |= set(f['roots'])
        for a, b in f['owners']:
            ed.setdefault(a, b)
    # keep only valid nodes
    V = set(roots) | set(ed)
    good = {z for z in V if ok_prime(z) and z not in rows}
    roots = {z for z in roots if z in good}
    ed = {a: b for a, b in ed.items() if a in good and b in good and a not in roots}
    # roots must divide D; owners must not
    roots = {z for z in roots if s.D % z == 0}
    ed = {a: b for a, b in ed.items() if s.D % a and b in (set(roots) | set(ed))}
    V = set(roots) | set(ed)
    ed = {a: b for a, b in ed.items() if a in V and b in V}
    # reachability
    kids = {}
    for a, b in ed.items():
        kids.setdefault(b, []).append(a)
    seen = set(); todo = list(roots)
    while todo:
        z = todo.pop()
        if z in seen:
            continue
        seen.add(z); todo.extend(kids.get(z, ()))
    roots = {z for z in roots if z in seen}
    ed = {a: b for a, b in ed.items() if a in seen and b in seen}
    # unique parent / acyclic check by construction; validate
    def prime_or_die(z):
        if not ok_prime(z):
            raise ValueError('non-prime node')
        return True

    try:
        C.validate_forest(s, sorted(roots), list(ed.items()), 128, prime_or_die)
    except Exception:
        return None
    a = C.Forest(s, sorted(roots), list(ed.items()), 128).lower()[0]
    return a, sorted(roots), [[x, y] for x, y in ed.items()]


def main():
    cands = {}
    for fn, tag in ((BINDIR+'extend_tmp.json', 'ext'), (BINDIR+'chain_fresh_tmp.json', 'fresh')):
        try:
            data = json.load(open(fn))
        except Exception:
            continue
        for r in data:
            key = tuple(tuple(x) for x in r['prefix'])
            cands.setdefault(key, []).append({'tag': tag, 'roots': r['roots'], 'owners': r['owners']})
    starts = json.load(open(BINDIR+'start_ext.json'))
    for st in starts:
        key = tuple(tuple(x) for x in st['prefix'])
        cands.setdefault(key, []).append({'tag': 'donor', 'roots': st['roots'], 'owners': st['owners']})
    out = []
    for key, fs in cands.items():
        print('=== ', key, 'forests', [f['tag'] for f in fs], flush=True)
        best = None
        # try all nonempty subsets
        import itertools
        for r in range(1, len(fs)+1):
            for comb in itertools.combinations(fs, r):
                res = merge_and_eval(key, list(comb))
                if res is None:
                    continue
                if best is None or res[0] > best[0]:
                    best = res
                    print('  combo', [f['tag'] for f in comb], 'floor', floor10(res[0]), flush=True)
        if best:
            out.append({'prefix': [list(x) for x in key], 'roots': best[1], 'owners': best[2],
                        'head': 128, 'floor': floor10(best[0]), 'closed': best[0] > B})
            print('  BEST floor', floor10(best[0]), 'closed', best[0] > B, flush=True)
    json.dump(out, open(BINDIR+'merged_tmp.json', 'w'))


if __name__ == '__main__':
    main()
