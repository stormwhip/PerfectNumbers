"""Replay a scoped offline overlay of the December 6 f12/h6 main-height-2 frontier."""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
DEC = HERE.parent
P19 = DEC.parent
sys.path[:0] = [str(DEC / 'F12'), str(P19 / 'Continuation' / 'F')]
from PlaneForest import B, C, T, exact_absence_bound
from BigPrime import MAX_SUBJECTS, PrimeRegistry
from H42DoubleTails import K

ROOT = (12, 6, 854308671269, 2)
# Digest newline-normalized bytes, independent of Git checkout newline settings.
BASE = 'd2a88581e894cffffe9f450d34c4519a1856769a5019d4a48268c0a6e701fdc3'
FRONTIER = '61e348299724e9e0dcae68c091a9567cff22358034843897ef20624ca5c14ad8'


def read(path):
    return json.loads(path.read_bytes())


def checked_read(path, digest):
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    assert sha256(raw).hexdigest() == digest, path
    return json.loads(raw)


def initial():
    doc = checked_read(DEC / 'Frontier.json', FRONTIER)
    assert doc['key'] == [19, 30]
    rows = sorted(tuple(r['scope']) for r in doc['rows'] if tuple(r['scope'][:4]) == ROOT)
    assert len(rows) == 33 and all(b[:len(a)] != a for a, b in zip(rows, rows[1:]))
    return rows


def verify(packet, frontier=None):
    assert __debug__ and packet['key'] == [19, 30] and tuple(packet['scope']) == ROOT
    roots = initial()
    if frontier is not None:
        assert sorted(tuple(s) for s in frontier if tuple(s[:4]) == ROOT) == roots
    base = checked_read(DEC / 'F12' / 'PlaneForest.json', BASE)['ecpp']
    new = packet['ecpp']
    assert new.keys().isdisjoint(base)
    sections = ('axes', 'cases', 'typed')
    all_rows = [r for section in sections for r in packet.get(section, [])]
    proofs = {tuple(r['scope']): (section, r) for section in sections for r in packet.get(section, [])}
    assert len(proofs) == len(all_rows)
    need = {p for s in [*roots, *proofs] for p in s[2::2]}
    need.update(r['owner'] for r in packet['axes'])
    for r in packet['cases']:
        f = r['forest']
        need.update(f['roots'])
        need.update(p for p, _ in f['owners'])
    for r in packet.get('typed', []):
        need.update(r['hints'])
    assert set(new) <= {str(p) for p in need}
    entries = {str(p): new[str(p)] if str(p) in new else base[str(p)] for p in need
               if str(p) in new or str(p) in base}
    keys = sorted(entries, key=int)
    lookup = {}
    for i in range(0, len(keys), MAX_SUBJECTS):
        chunk = keys[i:i+MAX_SUBJECTS]
        reg = PrimeRegistry({p: entries[p] for p in chunk})
        lookup.update({int(p): reg for p in chunk})
    K.H.setup()
    stock = K.H.O.owner_registry()

    @cache
    def auth(p):
        return lookup[p](p) if p in lookup else stock(p)

    @cache
    def state(s):
        if len(s) == 2:
            r = K.seed(s[1])
            assert r == {19: 30, T: 12, 130027: 6}
            return r
        r = state(s[:-2]); p, e = s[-2:]
        assert p not in r and auth(p) and e in K.H.F.E.split(r, p), s
        return {**r, p: e}

    seen, cuts, remaining, closed_roots = set(), [], [], []
    K.H.O.owner_registry = lambda: auth
    try:
        def walk(s):
            r = state(s)
            if s not in proofs:
                remaining.append(s)
                return False
            assert s not in seen
            seen.add(s)
            kind, z = proofs[s]
            if kind == 'axes':
                p = z['owner']
                assert p not in r and auth(p), s
                cut = K.Z.exact_split(r, p, z['spectrum'])
                members = cut['spectrum']
                if not members:
                    cuts.append(dict(scope=s, proof='empty_owner_spectrum'))
                    return True
                return all([walk((*s, p, e)) for e in members])
            if kind == 'typed':
                hints = z['hints']
                d = K.H.F.E.state(r)[-1]
                assert hints == sorted(set(hints)) and all(p not in r and d % p == 0 and auth(p) for p in hints), s
                cert = K.Z.close_leaf(r, list(s), tuple(hints))
                assert cert['closed'] is True and cert['scope'] == list(s), s
                cuts.append(dict(scope=s, proof=cert['why']))
                return True
            st = C.State(list(r.items()))
            assert not st.conflict, s
            f = z['forest']; q, edges, head = f['roots'], f['owners'], f['head']
            assert 1 <= head <= 1024
            C.validate_forest(st, q, edges, head, auth)
            a = C.Forest(st, q, edges, head).lower()[0]
            b = exact_absence_bound(list(st.rows.items()), q, edges, head, st.bad, B)
            assert a == b and a > B and len(str(a))-1 == z['floor'], s
            cuts.append(dict(scope=s, proof='forest', floor=z['floor']))
            return True

        for s in roots:
            if walk(s):
                closed_roots.append(s)
        assert set(proofs) == seen, sorted(set(proofs)-seen)[:5]
    finally:
        K.H.O.owner_registry = lambda: stock
    return dict(key=[19, 30], scope=ROOT, initial=roots, remaining=remaining,
                closed_roots=closed_roots, cuts=cuts,
                counts=dict(Counter(z['proof'] for z in cuts)),
                closed=not remaining)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packet', type=Path, default=HERE / 'Proof.json')
    args = parser.parse_args()
    start = perf_counter()
    check = verify(read(args.packet))
    print(f'{len(check["closed_roots"])}/33 roots; {len(check["remaining"])} refined remaining; '
          f'{perf_counter()-start:.3f}s', file=sys.stderr)
    print(json.dumps(check, separators=(',', ':')))
