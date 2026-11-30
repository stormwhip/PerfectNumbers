"""Certify a discovery growth result: replay with the frozen Compose kernel, then emit an accepted certificate."""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from K712 import *
from Growth import discover_roots, digits

CERTDIR = HERE / 'certs'


def load_pk(rec):
    tag = rec['tag']
    P = space()[tag]
    h = rec.get('h')
    if h is not None:
        P = P + [(residual()[tag]['pivot'], h)]
    return P


def certify(name, use_abs=False):
    rec = json.loads(Path(name).read_bytes())
    ck = prime_checker()
    P = load_pk(rec)
    bad = tuple(b for b in rec.get('bad', []) if b != 19)
    s = C.State(P, absent=bad)
    assert not s.conflict
    fixed = set(s.rows) | set(s.bad)
    roots = rec.get('roots') or discover_roots(s.D, fixed)
    owners = [tuple(e) for e in rec['added']]
    ecpp = dict(rec.get('ecpp', {}))
    ck_new = A.cache(A.Recheck(ecpp, {}).prime)

    def ckf(p):
        if p >= 2 ** 64 and str(p) in ecpp:
            return ck_new(p)
        return ck(p)
    head = rec['head']
    t0 = time.time()
    C.validate_forest(s, roots, owners, head, ckf)
    lb = C.Forest(s, roots, owners, head).lower()[0]
    abslb = None
    if use_abs:
        abslb = A.exact_absence_bound(P, roots, owners, head, s.bad, B)
    info = dict(win=lb > B, digits=digits(lb), roots=len(roots), owners=len(owners),
                head=head, secs=round(time.time() - t0, 1),
                abs_digits=None if abslb is None else digits(abslb))
    print(Path(name).name, rec['tag'], rec.get('h'), info, flush=True)
    if lb <= B:
        return None
    if abslb is not None and abslb <= B:
        return None
    tag = rec['tag']
    h = rec.get('h')
    cert = dict(tag=tag, h=h, head=head, bad=list(bad), roots=list(roots),
                owners=[[int(q), int(z)] for q, z in owners], ecpp={k: v for k, v in ecpp.items()},
                bound_digits=digits(lb), bound_bits=lb.bit_length(),
                source=Path(name).name,
                prefix=[[int(p), int(e)] for p, e in P])
    name_out = CERTDIR / ('accepted_%s_%s.json' % (tag.replace(',', '-'), 'row' if h is None else h))
    name_out.write_text(json.dumps(cert, separators=(',', ':')))
    print('   CERT', name_out.name, flush=True)
    return name_out


if __name__ == '__main__':
    assert __debug__
    use_abs = False
    for name in sys.argv[1:]:
        if name == '--abs':
            use_abs = True
            continue
        try:
            certify(name, use_abs)
        except Exception as ex:
            print('FAIL', name, type(ex).__name__, str(ex)[:200], flush=True)
