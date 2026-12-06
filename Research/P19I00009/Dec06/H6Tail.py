"""Verify the continuation of the exact (12,6) projection of the Dec06 replay."""
import json
import sys
from functools import cache
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
P19 = HERE.parent
R = P19.parent
sys.path[:0] = [str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'), str(R/'ProofTreeV22')]
from Recheck import C, exact_absence_bound
from BigPrime import PrimeRegistry

B = 10**2400
T = (19**31-1)//18
ROOT = (12, 6)


def verify(initial, packet, bank):
    assert __debug__ and packet['key'] == [19, 30] and packet['cell'] == list(ROOT)
    assert initial == sorted(initial) and len(initial) == len(set(map(tuple, initial)))
    assert all(tuple(s[:2]) == ROOT and len(s) >= 4 and len(s) % 2 == 0 for s in initial)
    assert all(a != b[:len(a)] for a, b in zip(initial, initial[1:]))
    sys.path.insert(0, str(P19/'Continuation/F'))
    from H42DoubleTails import K
    K.H.setup()
    stock = K.H.O.owner_registry()
    book = packet['ecpp']
    subjects = set()

    @cache
    def auth(p):
        n = str(p)
        if n in book:
            subjects.add(n)
        return PrimeRegistry({n: book.get(n, bank.get(n))})(p) if n in book or n in bank else stock(p)

    cases = {tuple(v['scope']): v for v in packet['cases']}
    axes = {tuple(v['scope']): v for v in packet['axes']}
    assert len(cases) == len(packet['cases']) and len(axes) == len(packet['axes'])
    arith = {tuple(v['scope']): v['hints'] for v in packet.get('arithmetic', [])}
    assert len(arith) == len(packet.get('arithmetic', []))
    assert len(set(cases) | set(axes) | set(arith)) == len(cases) + len(axes) + len(arith)
    cuts, empty, typed = [], [], []

    def descend(s, rows):
        a = cases.pop(s, None)
        w = axes.pop(s, None)
        hints = arith.pop(s, None)
        if hints is not None:
            st = K.H.F.E.state(rows)
            assert st is not None and hints == sorted(set(hints)), s
            assert all(st[2] % q == 0 and auth(q) for q in hints), s
            result = K.Z.close_leaf(rows, list(s), hints)
            assert result['scope'] == list(s) and result['closed'], (s, result)
            typed.append(list(s))
            return []
        if a is None and w is None:
            return [list(s)]
        if a is not None:
            st = C.State(list(rows.items()))
            assert not st.bad and not st.conflict, s
            r, e, h = (a['forest'][k] for k in ('roots','owners','head'))
            assert 1 <= h <= 1024
            C.validate_forest(st, r, e, h, auth)
            n = C.Forest(st, r, e, h).lower()[0]
            assert n == exact_absence_bound(list(st.rows.items()), r, e, h, st.bad, B), s
            assert n > B and len(str(n))-1 == a['floor'], s
            cuts.append(list(s))
            return []
        q = w['owner']
        actual = K.H.F.E.state(rows)
        assert actual is not None and auth(q) and q not in rows
        X, _, D = actual
        y, c = D, 0
        while y % q == 0:
            y //= q
            c += 1
        assert c > 0
        tail = c
        mass = X*y
        while mass*q**tail <= B:
            tail += 1
        assert mass*q**(tail-1) <= B < mass*q**tail
        spectrum = [e for e in range(c, tail) if K.H.F.E.state(rows | {q:e}) is not None]
        assert w['spectrum'] == spectrum == K.H.F.E.split(rows, q), s
        if not spectrum:
            empty.append(list(s))
        return [child for e in spectrum for child in descend(s+(q,e), rows | {q:e})]

    remaining = []
    try:
        K.H.O.owner_registry = lambda: auth
        for s in initial:
            rows = K.seed(6)
            assert rows == {19:30, T:12, 130027:6}
            for q,e in zip(s[2::2], s[3::2]):
                assert auth(q) and q not in rows and e in K.H.F.E.split(rows, q), s
                rows[q] = e
            remaining.extend(descend(tuple(s),rows))
    finally:
        K.H.O.owner_registry = lambda: stock
    assert not cases and not axes and not arith, (list(cases)[:3], list(axes)[:3], list(arith)[:3])
    assert subjects == set(book)
    return dict(initial=initial, remaining=sorted(remaining), strict_forest_cuts=sorted(cuts),
                empty_spectra=sorted(empty), arithmetic_cuts=sorted(typed))


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('packet', type=Path)
    p.add_argument('--predecessor', type=Path, default=HERE/'Frontier.json')
    args = p.parse_args()
    pre = json.loads(args.predecessor.read_bytes())
    initial = pre['remaining'] if 'remaining' in pre else [r['scope'] for r in pre['rows']
                                                          if r['scope'][3] == 1 and r['scope'][5] != 4]
    raw = (HERE/'F12/PlaneForest.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest() == 'd2a88581e894cffffe9f450d34c4519a1856769a5019d4a48268c0a6e701fdc3'
    bank = json.loads(raw)['ecpp']
    result = verify(initial, json.loads(args.packet.read_bytes()), bank)
    print(json.dumps(result,sort_keys=True))
