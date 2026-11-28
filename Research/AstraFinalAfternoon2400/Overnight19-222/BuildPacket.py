"""Assemble the frozen acceptance packet Overnight19222.json.gz from the best candidate forests.

Applicant-side assembly.  The packet is self-contained: branch prefixes, forests, both accepted
recurrence floors, and the complete ECPP evidence for every forest prime >= 2^64.
"""
import gzip, hashlib, json, glob, sys
sys.path.insert(0, 'Research/Nov25/Compose')
sys.path.insert(0, 'Research/Session20261126')
import Compose as C
from PivotCheck import floor10, exact_leaf

B = 10**2400
T, Rr = 7579985624053, 3705121363
U, V = 3789992812027, 108501737266216818637411
BINDIR = 'Research/AstraFinalAfternoon2400/Overnight19-222/'
NEED = [((19, 222), (T, 1), (Rr, 22), (U, 2)),
        ((19, 222), (T, 1), (Rr, 22), (U, 16)),
        ((19, 222), (T, 18), (Rr, 2), (V, 10)),
        ((19, 222), (T, 18), (Rr, 22), (V, 6)),
        ((19, 222), (T, 18), (Rr, 22), (V, 10))]


def candidates():
    out = {}
    # polish_tmp is keyed by str(prefix); reparent_tmp too
    for fn in (BINDIR+'polish_tmp.json', BINDIR+'reparent_tmp.json'):
        try:
            pol = json.load(open(fn))
        except Exception:
            continue
        for k, r in pol.items():
            out.setdefault(tuple(tuple(x) for x in r['prefix']), []).append(r)
    for fn in (BINDIR+'merged_tmp.json', BINDIR+'chain_ext_tmp.json',
               BINDIR+'chain_fresh_tmp.json', BINDIR+'start_ext.json'):
        try:
            data = json.load(open(fn))
        except Exception:
            continue
        for r in data:
            out.setdefault(tuple(tuple(x) for x in r['prefix']), []).append(r)
    return out


def main():
    cand = candidates()
    chosen = []
    need_primes = set()
    for key in NEED:
        best = None
        for rec in cand.get(key, []):
            P = tuple(tuple(x) for x in key)
            s = C.State(P)
            roots = [int(z) for z in rec['roots']]
            owners = [(int(a), int(b)) for a, b in rec['owners']]
            try:
                a = C.Forest(s, roots, owners, 128).lower()[0]
                b = exact_leaf(list(P), roots, owners, 128)
            except Exception as e:
                print('skip', key, e, flush=True)
                continue
            if best is None or a > best[0]:
                best = (a, b, roots, owners)
        assert best, ('no valid forest for', key)
        a, b, roots, owners = best
        for z in set(roots) | {x for x, y in owners}:
            if z >= 2**64:
                need_primes.add(z)
        chosen.append((key, roots, owners, a, b))
        print('chosen', key, 'floor', floor10(a), floor10(b), flush=True)
    # prime evidence is also needed for the fixed pivot constants >= 2^64
    for z in (T, Rr, U, V):
        if z >= 2**64:
            need_primes.add(z)

    # ---- harvest only the needed ECPP chains, streaming one packet at a time
    book = {}
    files = sorted(glob.glob('Research/**/*.json.gz', recursive=True))
    for fn in files:
        if len(book) == len(need_primes):
            break
        try:
            d = json.loads(gzip.decompress(open(fn, 'rb').read()))
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        e = d.get('ecpp')
        if isinstance(e, dict):
            for k, v in e.items():
                try:
                    kk = int(k)
                except (ValueError, TypeError):
                    continue
                if kk in need_primes and kk not in book:
                    book[kk] = v
    assert set(book) == need_primes, ('missing', sorted(need_primes - set(book))[:5])

    used = set()

    def chain_ok(q):
        n = q
        if n < 2**64:
            return C.pc.prime64(n)
        used.add(q)
        for step in book[n]:
            if step[0] != n:
                return False
            n = C.pc.level(*step)
        return bool(C.pc.prime64(n))

    out = {'frozen': '495c59f55456a70994ce7848487e0c4e262c1984', 'B_power10': 2400,
           'constants': {'T': T, 'R': Rr, 'U': U, 'V': V},
           'status': 'BEST_VERIFIED_SEALED_MACHINERY_BOUNDS_NOT_CLOSED',
           'branches': [], 'ecpp': {}}
    seal = [('thirds', 'Research/FinalNight2400/Root222/ThirdForests.json.gz'),
            ('forest1', 'Research/AstraFinalAfternoon2400/Nineteen/Forest222.json.gz'),
            ('forest2', 'Research/AstraFinalAfternoon2400/Nineteen/Forest222Stage2.json.gz'),
            ('last12', 'Research/AstraFinalAfternoon2400/Nineteen/Last18And1222.json.gz'),
            ('extra18', 'Research/AstraFinalAfternoon2400/Nineteen/Extra18x222.json.gz'),
            ('minor1', 'Research/AstraFinalAfternoon2400/Nineteen/First1Minor222.json.gz')]
    cover = [{'role': role, 'path': path,
              'sha256': hashlib.sha256(open(path, 'rb').read()).hexdigest()} for role, path in seal]
    out['sealed_cover'] = cover
    for key, roots, owners, a, b in chosen:
        s = C.State(key)
        V_ = set(roots) | {x for x, y in owners}
        assert all(chain_ok(z) for z in V_)
        out['branches'].append({'prefix': [[q, h] for q, h in key], 'roots': roots,
                                'owners': [[x, y] for x, y in owners], 'head': 128,
                                'floor10': floor10(a), 'floor2_floor10': floor10(b),
                                'closed': bool(a > B and b > B)})
    for z in sorted(need_primes):
        assert chain_ok(z), ('bad chain', z)
    assert used == need_primes, 'unused chain'
    for z in sorted(need_primes):
        out['ecpp'][str(z)] = book[z]
    data = json.dumps(out, separators=(',', ':')).encode()
    comp = gzip.compress(data, 9, mtime=0)
    open(BINDIR+'Overnight19222.json.gz', 'wb').write(comp)
    print('wrote Overnight19222.json.gz', len(comp), 'bytes sha256',
          hashlib.sha256(comp).hexdigest(), flush=True)
    print('ecpp keys', len(out['ecpp']), flush=True)


if __name__ == '__main__':
    main()
