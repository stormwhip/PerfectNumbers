"""Seal one root-31 exact row into a {e,pivot,cases,ecpp} packet.

Discovery output only: all arithmetic is rebuilt by ForestVerify.py and by the
independent Audit/Check31Forest.py from the frozen row and the embedded ECPP
chains.  Cases for first fibers that are not proved here are left null (open).
"""
import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import P, B, state, split  # noqa: E402
from PivotCheck import C, exact_leaf  # noqa: E402


def load_ecpp():
    p = HERE / 'ecpp_harvest.json'
    return json.loads(p.read_text())


def seal(h, roots, owners, head, outpath, ecpp_db=None):
    """owners: list of [prime, parent].  Only the exact first fiber h is closed."""
    row = ((P, 2),)
    domain, tail = split(row, 331)
    cases = {str(r[-1][1]): None for r in domain}
    assert str(h) in cases, 'first not in live domain'
    roots = [int(q) for q in roots]
    owners = [[int(q), int(z)] for q, z in owners]
    node = {'type': 'forest', 'roots': roots, 'owners': owners, 'head': int(head)}
    # local sanity: the forest must be valid and give a strict lower bound in this state
    s = C.State([(P, 2), (331, h)])
    primes = set(roots) | {q for q, _ in owners}

    db = ecpp_db if ecpp_db is not None else load_ecpp()
    need = {str(q) for q in primes if q >= 2 ** 64}
    cert = {}
    for q in need:
        rows = db.get(str(q))
        assert rows, f'no sealed ECPP chain for {q}'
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
    assert min(lo, ex) > B, ('bound not strict', len(str(lo)) - 1, len(str(ex)) - 1)
    cases[str(h)] = node
    packet = {'e': 2, 'pivot': 331, 'cases': cases, 'ecpp': cert}
    raw = gzip.compress(json.dumps(packet, separators=(',', ':')).encode(), mtime=0)
    Path(outpath).write_bytes(raw)
    from hashlib import sha256
    return {'path': str(outpath), 'sha256': sha256(raw).hexdigest(),
            'digits': len(str(min(lo, ex))) - 1, 'nodes': len(owners),
            'ecpp': len(cert), 'first': h}


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('source')
    ap.add_argument('out')
    a = ap.parse_args()
    src = json.loads(Path(a.source).read_text())
    print(json.dumps(seal(src['h'], src['roots'], src['owners'], src['head'], a.out)))
