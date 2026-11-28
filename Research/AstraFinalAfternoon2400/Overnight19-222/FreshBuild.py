"""DISCOVERY: from-scratch compulsory factor-chain forest builder for one branch.

Starts from the small compulsory prime divisors of D and grows the sigma-chain forest,
factoring odd(sigma(z^f)) of every node on the current minimising witness path with sympy.
Only primes < 2^64 are admitted (deterministic certificates).
"""
import gzip, json, sys, time
from math import gcd, isqrt

sys.path.insert(0, 'Research/Nov25/Compose')
sys.path.insert(0, 'Research/Session20261126')
sys.path.insert(0, 'Research/AstraFinalAfternoon2400/Nineteen')
import Compose as C
from PivotCheck import floor10
import Pock

B = 10**2400
T, Rr = 7579985624053, 3705121363
U, V = 3789992812027, 108501737266216818637411
BINDIR = 'Research/AstraFinalAfternoon2400/Overnight19-222/'


def sig(q, h):
    return (q**(h+1)-1)//(q-1)


def sieve(n):
    bs = bytearray([1])*(n+1)
    bs[0] = bs[1] = 0
    for i in range(2, isqrt(n)+1):
        if bs[i]:
            bs[i*i::i] = bytearray(len(bs[i*i::i]))
    return [i for i in range(3, n+1) if bs[i]]


SMALLP = sieve(100000)


def rho(n, budget=150000):
    if n % 2 == 0:
        return 2
    for c in (1, 2, 3, 5, 7, 11):
        x = y = 2
        for _ in range(budget):
            x = (x*x+c) % n
            y = (y*y+c) % n; y = (y*y+c) % n
            g = gcd(abs(x-y), n)
            if 1 < g < n:
                return g
        if g == n:
            continue
    return None


def pm1(n, B1=30000):
    a = 2
    for p in SMALLP:
        if p > B1:
            break
        e = p
        while e*p <= B1:
            e *= p
        a = pow(a, e, n)
    g = gcd(a-1, n)
    return g if 1 < g < n else None


def factor_cheap(n, deadline):
    out = {}
    rem = n
    for p in SMALLP:
        if rem % p == 0:
            c = 0
            while rem % p == 0:
                rem //= p; c += 1
            out[p] = c
        if p*p > rem:
            break
    if rem > 1:
        if rem < 10**32:
            import sympy
            try:
                for p, e in sympy.factorint(rem).items():
                    out[p] = out.get(p, 0)+e
            except Exception:
                pass
        elif rem < 10**50 and time.time() < deadline:
            stack = [rem]; guard = 0
            while stack and guard < 30 and time.time() < deadline:
                guard += 1
                m = stack.pop()
                if m == 1:
                    continue
                if m < 2**64 and C.pc.prime64(m):
                    out[m] = out.get(m, 0)+1
                    continue
                d = rho(m) or pm1(m)
                if d is None:
                    continue
                stack.extend([d, m//d])
    return out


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


_CHAINS = {}
_POCK = {}
_POCK_OK = set()


def load_chains():
    import glob
    files = glob.glob('Research/FinalNight2400/Root222/*.json.gz')
    files += glob.glob('Research/AstraFinalAfternoon2400/Nineteen/*.json.gz')
    files += glob.glob('Research/AstraFinalAfternoon2400/Seven/*.json.gz')
    files += glob.glob('Research/AstraFinalAfternoon2400/Propagation/*.json.gz')
    for fn in files:
        try:
            d = json.loads(gzip.decompress(open(fn, 'rb').read()))
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        for key in ('ecpp', 'pock'):
            b = d.get(key)
            if isinstance(b, dict):
                for k, v in b.items():
                    try:
                        kk = int(k)
                    except (ValueError, TypeError):
                        continue
                    if kk >= 2**64:
                        (_CHAINS if key == 'ecpp' else _POCK).setdefault(kk, v)
    print('chains', len(_CHAINS), 'pock', len(_POCK), flush=True)


def chain_prime(p):
    n = p
    if n < 2**64:
        return bool(C.pc.prime64(n))
    if n in _POCK_OK:
        return True
    ch = _CHAINS.get(n)
    if ch:
        try:
            for step in ch:
                if step[0] != n:
                    return False
                n = C.pc.level(*step)
            if C.pc.prime64(n):
                return True
        except Exception:
            pass
    w = _POCK.get(n)
    if w:
        try:
            F = 1
            for q, e, g in w:
                F *= q**e
            if F*F > p and (p-1) % F == 0:
                for q, e, g in w:
                    if not chain_prime(q):
                        return False
                    if not (1 < g < p):
                        return False
                    if pow(g, p-1, p) != 1 or gcd(pow(g, (p-1)//q, p)-1, p) != 1:
                        return False
                _POCK_OK.add(n)
                return True
        except Exception:
            pass
    if p < 10**32:
        try:
            up = json.load(open(BINDIR+'_newpock.json'))
        except Exception:
            up = {}
        sub = Pock.attempt(p)
        if sub is not None:
            rows = sub[str(p)]
            F = 1
            for q, e, g in rows:
                F *= q**e
            if F*F > p and (p-1) % F == 0 and all(pow(g, p-1, p) == 1 and
                                                 gcd(pow(g, (p-1)//q, p)-1, p) == 1 for q, e, g in rows):
                _POCK[p] = rows
                for k in sub:
                    up[k] = sub[k]
                json.dump(up, open(BINDIR+'_newpock.json', 'w'))
                _POCK_OK.add(p)
                return True
    return False


def run(br, fresh=True, tlimit=600, max_rounds=40):
    f, g, j, q = br['f'], br['g'], br['j'], br['q']
    P = ((19, 222), (T, f), (Rr, g), (q, j))
    s = C.State(P)
    rows = dict(P)
    if fresh:
        roots = set(sdivs(s.D))
        edges = {}
    else:
        roots = set(br['roots'])
        edges = {a: b for a, b in br['owners']}
    t0 = time.time()
    best = (-1, None)
    stag = 0
    for rnd in range(max_rounds):
        F = C.Forest(s, sorted(roots), list(edges.items()), 128, record=True)
        b, mark = F.lower()
        if b > best[0]:
            best = (b, (set(roots), dict(edges)))
        print('  round %2d floor %d nodes %d roots %d edges %d (%.0fs)' %
              (rnd, floor10(b), len(F.V), len(roots), len(edges), time.time()-t0), flush=True)
        if b > B:
            print('  *** CLOSED', floor10(b), flush=True)
            return roots, edges, b, True
        if time.time()-t0 > tlimit:
            break
        path = list(F.witness(mark))
        todo = []
        for z, ff, Cv in path:
            if ff <= 0 or z < 2:
                continue
            if (ff+1)*z.bit_length()*0.30103 > 1400:
                continue
            if time.time()-t0 > tlimit:
                break
            S = sig(z, ff)//(2 if ff % 2 else 1)
            fac = factor_cheap(S, min(time.time()+3, t0+tlimit))
            for p, a in fac.items():
                todo.append((p, a, z))
        added = 0
        rejected = {}
        for p, a, z in todo:
            if p < 2 or p in rows or p in roots or p in edges or p in F.V:
                rejected['dup'] = rejected.get('dup', 0)+1
                continue
            if not chain_prime(p):
                rejected['uncertified'] = rejected.get('uncertified', 0)+1
                continue
            if s.D % p == 0:
                roots.add(p); added += 1
            else:
                edges[p] = z; added += 1
        print('    candidates %d added %d rejected %r' % (len(todo), added, rejected), flush=True)
        if added == 0:
            stag += 1
            if stag >= 2:
                break
        else:
            stag = 0
    roots, edges = best[1]
    return roots, edges, best[0], best[0] > B


def worker(arg):
    path, i, kw = arg
    starts = json.load(open(path))
    st = starts[i]
    prefix = st['prefix']
    bb = {'f': prefix[1][1], 'g': prefix[2][1], 'j': prefix[3][1], 'q': prefix[3][0]}
    bb['roots'] = st['roots']; bb['owners'] = [tuple(e) for e in st['owners']]
    print('=== branch', prefix, flush=True)
    roots, edges, b, closed = run(bb, **kw)
    return {'branch': i, 'prefix': prefix, 'closed': bool(closed), 'floor': floor10(b),
            'roots': sorted(roots), 'owners': [[a, c] for a, c in edges.items()],
            'pock': {str(k): v for k, v in _POCK.items() if k >= 2**64}}


def main():
    import multiprocessing as mp
    load_chains()
    path = sys.argv[1]
    mode = sys.argv[2]  # fresh | extend
    idx = [int(a) for a in ','.join(sys.argv[3:]).split(',') if a]
    kw = {'fresh': mode == 'fresh'}
    with mp.Pool(len(idx), initializer=load_chains) as pool:
        res = pool.map(worker, [(path, i, kw) for i in idx])
    tag = 'fresh' if kw['fresh'] else 'ext'
    json.dump(res, open(BINDIR+'chain_%s_tmp.json' % tag, 'w'))
    for r in res:
        print('BRANCH', r['prefix'], 'floor', r['floor'], 'closed', r['closed'], 'edges', len(r['owners']), flush=True)


if __name__ == '__main__':
    main()
