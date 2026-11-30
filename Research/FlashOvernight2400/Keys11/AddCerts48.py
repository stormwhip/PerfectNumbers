"""Add/refresh certificate files for (11,48) second-layer cells that are now closed."""
import sys, json, gzip
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
import Cell48
from Cell48 import C, T, B, K
from GenCerts48 import REM, closed_record, slim_book, big_pool_book, CERT


def main():
    sys.set_int_max_str_digits(0)
    import Verify11 as V
    todo = []
    for f in (12, 16):
        for h in REM[f]:
            if not (CERT / f'cell48_{f}_{h}.json').exists():
                rec = closed_record(f, h)
                if rec:
                    todo.append((f, h, rec))
    print('new cells', [(f, h) for f, h, _ in todo], flush=True)
    if not todo:
        return
    # merge primality books (existing certs/ecpp48 + fresh donor books)
    book = json.loads((CERT / 'ecpp48.json').read_bytes()) if (CERT / 'ecpp48.json').exists() else {}
    tb = slim_book() | big_pool_book()
    used = set()
    for f, h, (roots, owners, head, src) in todo:
        used |= {q for q in roots if q >= 2 ** 64}
        used |= {q for pr in owners for q in pr if q >= 2 ** 64}
        rec = dict(key=[11, 48], first=f, h=h, pivot=K[f], roots=roots,
                   owners=[[int(q), int(z)] for q, z in owners], head=head, source=src, floor=None)
        (CERT / f'cell48_{f}_{h}.json').write_text(json.dumps(rec, separators=(',', ':')) + '\n')
    for q in used:
        if str(q) not in book:
            book[str(q)] = tb[str(q)]
    (CERT / 'ecpp48.json').write_text(json.dumps(book, separators=(',', ':')) + '\n')
    V.ECPP.update(book)
    for f, h, (roots, owners, head, src) in todo:
        rows = [(11, 48), (T, f), (K[f], h)]
        s = V.State(rows)
        if s.conflict:
            raise SystemExit('conflict %d %d' % (f, h))
        edges = [(int(q), int(z)) for q, z in owners]
        V.validate_forest(s, roots, edges, head, V.prime_any)
        a = V.Forest(s, roots, edges, head).lower()[0]
        b = V.exact_leaf(rows, roots, edges, head)
        if not (a > B and b > B):
            raise SystemExit('cell not strict %d %d %d %d' % (f, h, V.floor10(a), V.floor10(b)))
        p = CERT / f'cell48_{f}_{h}.json'
        rec = json.loads(p.read_bytes())
        rec['floor'] = min(V.floor10(a), V.floor10(b))
        p.write_text(json.dumps(rec, separators=(',', ':')) + '\n')
        print('ADDED cert', f, h, 'floors', V.floor10(a), V.floor10(b), 'edges', len(edges), flush=True)
    print('ecpp48 now', len(book), flush=True)


if __name__ == '__main__':
    main()
