"""Fast start-forest search restricted to the sealed Root222/Nineteen packets (no full-corpus pass)."""
import gzip, json, glob, sys
from math import gcd

sys.path.insert(0, 'Research/Nov25/Compose')
sys.path.insert(0, 'Research/Session20261126')
import Compose as C
from PivotCheck import floor10, exact_leaf

B = 10**2400
T, Rr = 7579985624053, 3705121363
U, V = 3789992812027, 108501737266216818637411
TARGETS = [
    {'f': 1, 'g': 22, 'j': 2, 'q': U},
    {'f': 1, 'g': 22, 'j': 16, 'q': U},
    {'f': 18, 'g': 2, 'j': 10, 'q': V},
    {'f': 18, 'g': 22, 'j': 6, 'q': V},
    {'f': 18, 'g': 22, 'j': 10, 'q': V},
]

book = {}
files = glob.glob('Research/FinalNight2400/Root222/*.json.gz') + \
        glob.glob('Research/AstraFinalAfternoon2400/Nineteen/*.json.gz') + \
        glob.glob('Research/AstraFinalAfternoon2400/Seven/*.json.gz') + \
        glob.glob('Research/AstraFinalAfternoon2400/Propagation/*.json.gz') + \
        glob.glob('Research/AstraFinalAfternoon2400/ElevenThirteen/*.json.gz')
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
                out.append((x[0], [tuple(e) for e in x[1]],
                            x[2] if len(x) == 3 and isinstance(x[2], int) else 128))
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
    for f in out:
        allforests.append((fn, f))
print('files', len(files), 'forests', len(allforests), 'chains', len(book), flush=True)
_vc = {}


def ok_prime(q):
    if q in _vc:
        return _vc[q]
    n = q
    r = True
    if n < 2**64:
        r = C.pc.prime64(n)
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


def sdivs(D, lim=10**6):
    out = {}
    dd = D
    p = 3
    while p < lim:
        if dd % p == 0:
            c = 0
            while dd % p == 0:
                dd//=p; c += 1
            out[p] = c
        p += 2
    return out


def adapt(s, rows, sdiv, K, O):
    R2 = [z for z in K if z in sdiv]
    if not R2:
        return None
    kids = {}
    for ch, par in O:
        kids.setdefault(par, []).append(ch)
    Vv = set(R2); stack = list(R2)
    while stack:
        z = stack.pop()
        for ch in kids.get(z, ()):
            if ch not in Vv:
                Vv.add(ch); stack.append(ch)
    edges = {}
    for ch, par in O:
        if ch in Vv and par in Vv and ch not in edges:
            edges[ch] = par
    changed = True
    while changed:
        changed = False
        for ch in list(edges):
            if s.D % ch == 0 or ch in rows or not ok_prime(ch):
                rem = set([ch]); st = [ch]
                while st:
                    z = st.pop()
                    for kk in kids.get(z, ()):
                        if kk in Vv and kk not in rem:
                            rem.add(kk); st.append(kk)
                Vv -= rem
                edges = {a: b for a, b in edges.items() if a in Vv and b in Vv}
                changed = True
                break
    Vv = set(R2) | set(edges)
    edges = {a: b for a, b in edges.items() if a in Vv and b in Vv}
    if not all(ok_prime(z) and z not in rows and s.D % z == 0 for z in R2):
        return None
    if not all(ok_prime(a) and a not in rows and s.D % a and b in Vv for a, b in edges.items()):
        return None
    return tuple(sorted(R2)), tuple(edges.items())


out = []
for TA in TARGETS:
    P = ((19, 222), (T, TA['f']), (Rr, TA['g']), (TA['q'], TA['j']))
    s = C.State(P)
    rows = dict(P)
    sdiv = sdivs(s.D)
    cand = []
    for fi, (fn, (K, O, head)) in enumerate(allforests):
        a = adapt(s, rows, sdiv, K, O)
        if not a:
            continue
        try:
            b = C.Forest(s, a[0], list(a[1]), head).lower()[0]
        except Exception:
            continue
        cand.append((b, fn, a[0], a[1]))
    cand.sort(key=lambda z: -z[0])
    print('branch', (TA['f'], TA['g'], TA['j']), 'valid', len(cand), 'top', [(floor10(c[0]), len(c[3])) for c in cand[:6]], flush=True)
    b, fn, R2, E = cand[0]
    out.append({'prefix': [[q, h] for q, h in P], 'roots': list(R2),
                'owners': [[a, c] for a, c in E], 'head': 128, 'floor': floor10(b), 'source': fn})
json.dump(out, open('Research/AstraFinalAfternoon2400/Overnight19-222/start_ext.json', 'w'))
print('wrote start_ext.json', flush=True)
