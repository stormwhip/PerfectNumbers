"""Assess transplantable donor forests for root-7 low-key cells.

For a fixed exact prefix P, take every bank prime that truly divides the exact residual D as a
root, then attach all bank edge hints reachable from those roots (edges are only hints; the
frozen Compose kernel re-derives activation from actual divisibility).  Both acceptance
recurrences are evaluated: Compose.Forest.lower and PivotCheck.exact_leaf.

Run:
  python -I -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/AssessLow.py 24
  python -I -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/AssessLow.py 16 [--only 100,96]
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(Path(r'E:\PerfectNumbers\Research\Session20261126')))
from PivotCheck import C, B, exact_leaf   # noqa: E402
from Bank7low import bank, Book           # noqa: E402

B_BITS = B.bit_length()
DATA = {   # key -> (e, pivot, direct domain)  (recon-verified)
    24: (24, 31280679788951, list(range(2, 88, 2))),
    16: (16, 2767631689, None),
    4: (4, 2801, None),
    6: (6, 4733, None),
    10: (10, 293459, None),
}


def recon():
    return json.loads((HERE / 'ReconLow.json').read_text())


def fixed_key(e):
    d = recon()['keys'][str(e)]
    return d['pivot'], [int(x) for x in d['domain']]


def check_book(book, q):
    try:
        return book.prime(q)
    except Exception:
        return False


def transplant(s, bk, book, head, max_nodes=4000):
    from GrowthLow import trial_factor
    rows = set(s.rows)
    bad = set(s.bad)
    D = s.D
    P = bk['primes']
    adj = bk['adj']
    roots = sorted(p for p in P if p not in rows and p not in bad and D % p == 0)
    roots = [q for q in roots if check_book(book, q)]
    fac, _rem = trial_factor(D)          # true small prime divisors of the exact residual
    roots.extend(sorted(p for p in fac if p not in rows and p not in bad and p not in roots))
    seen = set(roots)
    edge = []
    stack = list(roots)
    while stack and len(seen) < max_nodes:
        z = stack.pop()
        for q in adj.get(z, ()):
            if q in seen or q in rows or q in bad:
                continue
            if D % q == 0:
                continue          # such a prime must be a root
            if not check_book(book, q):
                continue
            seen.add(q)
            edge.append((q, z))
            stack.append(q)
    return roots, edge


def assess_cell(e, pivot, f, head=64, max_nodes=4000, verbose=True, bk=None, book=None):
    P = [(7, e), (pivot, f)]
    s = C.State(P)
    assert not s.conflict, (e, f, 'conflict')
    if bk is None:
        bk = bank()
    if book is None:
        book = Book(bk['ecpp'], bk['pock'])
    t0 = time.time()
    roots, edge = transplant(s, bk, book, head, max_nodes)
    t1 = time.time()
    C.validate_forest(s, roots, edge, head, book.prime)
    a = C.Forest(s, roots, edge, head).lower()[0]
    t2 = time.time()
    b = exact_leaf(P, roots, edge, head)
    t3 = time.time()
    gap = B_BITS - s.base.bit_length()
    winner = min(a, b) > B
    rec = dict(e=e, f=f, gap0=gap, roots=len(roots), edges=len(edge), head=head,
               compose_bits=a.bit_length(), leaf_bits=b.bit_length(),
               floor=min(len(str(a)), len(str(b))) - 1, win=winner,
               secs=[round(t1 - t0, 1), round(t2 - t1, 1), round(t3 - t2, 1)])
    if verbose:
        print(json.dumps(rec), flush=True)
    rec['ok'] = winner
    return rec


def main():
    assert __debug__
    e = int(sys.argv[1])
    only = None
    head = 64
    for i, a in enumerate(sys.argv):
        if a == '--only':
            only = set(int(x) for x in sys.argv[i + 1].split(','))
        if a == '--head':
            head = int(sys.argv[i + 1])
    pivot, dom = fixed_key(e)
    if e == 24:
        inherited = {76, 84, 86}          # accepted UnifiedEvening2400/B Cross packet
    elif e == 16:
        rec = recon()
        inherited = set(rec['packs']['7x16']['covered']) | set(rec['packs']['7x16']['gemini'])
    else:
        inherited = set()
    left = [f for f in dom if f not in inherited]
    todo = [f for f in left if only is None or f in only]
    bk = bank()
    book = Book(bk['ecpp'], bk['pock'])
    out = []
    for f in todo:
        try:
            out.append(assess_cell(e, pivot, f, head=head, bk=bk, book=book))
        except Exception as ex:
            out.append(dict(e=e, f=f, error=type(ex).__name__ + ':' + str(ex)[:200]))
            print('ERR', f, type(ex).__name__, str(ex)[:200], flush=True)
    nm = 'assess_%d.json' % e
    (HERE / nm).write_text(json.dumps(out, separators=(',', ':')))
    wins = [r['f'] for r in out if r.get('ok')]
    print('WINS', e, wins, 'of', len(todo), flush=True)


if __name__ == '__main__':
    main()
