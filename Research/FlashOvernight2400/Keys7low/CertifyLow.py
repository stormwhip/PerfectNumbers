"""Certify a winning exact cell: rebuild the transplanted forest, replay the frozen Compose
kernel and PivotCheck.exact_leaf, and emit a self-contained certificate.

Run:
  python -I -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/CertifyLow.py
(then AssembleLow.py harvests assess_*.json and calls certify_cell for every win)
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(Path(r'E:\PerfectNumbers\Research\Session20261126')))
from PivotCheck import C, B, exact_leaf       # noqa: E402
from Bank7low import bank, Book               # noqa: E402
from AssessLow import transplant, fixed_key   # noqa: E402


def digits(n):
    return len(str(n)) - 1


def certify_cell(e, f, head=128, outdir=None):
    pivot, dom = fixed_key(e)
    assert f in dom
    P = [(7, e), (pivot, f)]
    s = C.State(P)
    assert not s.conflict
    bk = bank()
    book = Book(bk['ecpp'], bk['pock'])
    roots, edge = transplant(s, bk, book, head)
    C.validate_forest(s, roots, edge, head, book.prime)
    a = C.Forest(s, roots, edge, head).lower()[0]
    b = exact_leaf(P, roots, edge, head)
    if min(a, b) <= B:
        return None
    ecpp = {str(q): bk['ecpp'][str(q)] for q in book.used_ecpp}
    pock = {str(q): bk['pock'][str(q)] for q in book.used_pock}
    cert = dict(key=[7, e], pivot=int(pivot), first=int(f), prefix=[[7, e], [pivot, f]],
                head=int(head), roots=[int(q) for q in roots],
                owners=[[int(q), int(z)] for q, z in edge],
                ecpp=ecpp, pock=pock,
                compose_bits=a.bit_length(), leaf_bits=b.bit_length(),
                bound_digits=int(min(digits(a), digits(b))),
                source='transplant-bank+small-divisors')
    outdir = Path(outdir) if outdir else HERE / 'certs'
    outdir.mkdir(exist_ok=True)
    path = outdir / ('%d_%d.json' % (e, f))
    path.write_text(json.dumps(cert, separators=(',', ':')))
    return path


if __name__ == '__main__':
    assert __debug__
    e, f = int(sys.argv[1]), int(sys.argv[2])
    head = int(sys.argv[3]) if len(sys.argv) > 3 else 128
    t0 = time.time()
    p = certify_cell(e, f, head)
    print('CERT', p, 'secs', round(time.time() - t0, 1), flush=True)
