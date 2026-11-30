"""Replay a discovery growth result with the frozen Compose kernel (acceptance-path check)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from K712 import *


def load_pk(rec):
    tag = rec['tag']
    P = space()[tag]
    h = rec.get('h')
    if h is not None:
        P = P + [(residual()[tag]['pivot'], h)]
    return P


def replay(rec, extra_ecpp=None):
    ck = prime_checker()
    P = load_pk(rec)
    bad = tuple(b for b in rec.get('bad', []) if b != 19)
    s = C.State(P, absent=bad)
    assert not s.conflict
    fixed = set(s.rows) | set(s.bad)
    roots = rec.get('roots')
    if not roots:
        from Growth import discover_roots
        roots = discover_roots(s.D, fixed)
    owners = [tuple(e) for e in rec['added']]
    ecpp = dict(rec.get('ecpp', {}))
    if extra_ecpp:
        ecpp.update(extra_ecpp)
    ck_base = prime_checker()
    ck_new = A.cache(A.Recheck(ecpp, {}).prime)

    def ckf(p):
        if p >= 2 ** 64 and str(p) in ecpp:
            return ck_new(p)
        return ck_base(p)
    head = rec['head']
    C.validate_forest(s, roots, owners, head, ckf)
    lb = C.Forest(s, roots, owners, head).lower()[0]
    return lb, dict(digits=len(str(lb)) - 1, win=lb > B, roots=len(roots), owners=len(owners), head=head)


if __name__ == '__main__':
    assert __debug__
    for name in sys.argv[1:]:
        rec = json.loads(Path(name).read_bytes())
        lb, info = replay(rec)
        print(name, 'tag', rec['tag'], 'h', rec.get('h'), info, flush=True)
