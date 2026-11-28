"""Seal a closed fiber found by Attach (generated ECPP chains included) and verify locally."""
import gzip
import json
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126'), str(HERE)]
from Replay import P, B, split  # noqa: E402
from PivotCheck import C, exact_leaf  # noqa: E402


def load_all_ecpp():
    db = {}
    hp = HERE / 'ecpp_harvest.json'
    if hp.exists():
        db.update(json.loads(hp.read_text()))
    gp = HERE / 'ecpp_gen.json'
    if gp.exists():
        gen = json.loads(gp.read_text())
        for k, v in gen.items():
            db.setdefault(k, v)
    return db


def seal(h, roots, owners, head, outpath, db=None):
    domain, tail = split(((P, 2),), 331)
    cases = {str(r[-1][1]): None for r in domain}
    assert str(h) in cases, ('first not live', h)
    roots = [int(q) for q in roots]
    owners = [[int(q), int(z)] for q, z in owners]
    node = {'type': 'forest', 'roots': roots, 'owners': owners, 'head': int(head)}
    s = C.State([(P, 2), (331, h)])
    db = db if db is not None else load_all_ecpp()
    primes = set(roots) | {q for q, _ in owners}
    need = {str(q) for q in primes if q >= 2 ** 64}
    cert = {}
    for q in need:
        rows = db.get(str(q))
        assert rows, ('missing ECPP chain', q)
        cert[str(q)] = rows

    def prime(q):
        t = q
        if q >= 2 ** 64:
            rows = cert[str(q)]
            for a in rows:
                assert a[0] == t
                t = C.pc.level(*a)
        assert C.pc.prime64(t)
        return True

    C.validate_forest(s, roots, [tuple(e) for e in owners], int(head), prime)
    lo = C.Forest(s, roots, {q: z for q, z in owners}, int(head)).lower()[0]
    ex = exact_leaf([(P, 2), (331, h)], roots, [tuple(e) for e in owners], int(head))
    assert min(lo, ex) > B, ('not strict', len(str(lo)) - 1, len(str(ex)) - 1)
    cases[str(h)] = node
    packet = {'e': 2, 'pivot': 331, 'cases': cases, 'ecpp': cert}
    raw = gzip.compress(json.dumps(packet, separators=(',', ':')).encode(), mtime=0)
    Path(outpath).write_bytes(raw)
    return {'path': str(outpath), 'sha256': sha256(raw).hexdigest(),
            'digits': len(str(min(lo, ex))) - 1, 'nodes': len(owners),
            'ecpp': len(cert), 'first': h}


if __name__ == '__main__':
    src = json.loads(Path(sys.argv[1]).read_text())
    out = HERE / f"Certificate31Two_first{sys.argv[2] if len(sys.argv) > 2 else src['h']}.json.gz"
    print(json.dumps(seal(src['h'], src['roots'], src['owners'], src['head'], out)))
