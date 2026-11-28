"""Cold, stdlib-only verifier for the (11,18) fully-factored-fiber no-go memo.

Verifies, from frozen repository data and the recorded bounds only:

  bounds_iter.json   - the direct forest leaf for each of the six fibers whose
                       compulsory D is completely factored (roots = the full
                       D factorization, owners discovered from the local bank);
                       requires: exact state, D = prod roots^v, valid forest,
                       both recurrences, recorded floors, all floors < 2400
                       (no closure claimed);
  split_candidates.json - the recorded nested split trials (split on a compulsory
                       root z; each admissible exponent f is either closed by
                       X*z^f > B, or a stored child forest leaf).  Every stored
                       leaf is re-validated and re-bounded; every admissible f is
                       checked to be covered; the memo's claim is only "still
                       open" (some admissible f remain below B), so no packet is
                       sealed.

Run (Windows or WSL, no bank needed):
    python -I -S -B -X int_max_str_digits=0 Verify21.py
"""
from functools import cache
from hashlib import sha256
from math import gcd, prod
from pathlib import Path
import gzip
import json
import sys

sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO / 'Research/Nov25/Compose'),
                str(REPO / 'Research/Session20261126'),
                str(REPO / 'Research/AstraFinalAfternoon2400/ElevenThirteen')]
import Compose as C                                     # noqa: E402
from PivotCheck import exact_leaf, floor10              # noqa: E402
import Coverage                                         # noqa: E402

B = 10 ** 2400
T = 6115909044841454629
ECPP = REPO / 'Research/NightOrder/ECPP'
POCK = Coverage.POCK
FIBERS = (1, 2, 4, 10, 22, 28)


def prime64(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        v = pow(a, d, n)
        if v in (1, n - 1):
            continue
        for _ in range(s - 1):
            v = v * v % n
            if v == n - 1:
                break
        else:
            return False
    return True


def ecpp_steps(z):
    path = ECPP / (sha256(str(z).encode()).hexdigest()[:24] + '.json.gz')
    if not path.is_file():
        return None
    return json.loads(gzip.decompress(path.read_bytes()))


@cache
def certified(z):
    if z < 2 ** 64:
        return prime64(z)
    steps = ecpp_steps(z)
    if steps is not None:
        q = z
        for step in steps:
            if step[0] != q:
                return False
            q = C.pc.level(*step)
        return prime64(q)
    if z in POCK:
        q = z
        fs = POCK[z]
        f = prod(fs)
        if not (f * f > q and (q - 1) % f == 0 and pow(2, q - 1, q) == 1):
            return False
        return all(certified(x) and gcd(pow(2, (q - 1) // x, q) - 1, q) == 1
                   for x in fs)
    return False


def state(rows):
    s = C.State(rows)
    assert not s.conflict, ('conflict', [r[0] for r in rows])
    return s


def check_leaf(s, leaf, head=None, claim=None):
    roots = leaf['roots']
    owners = [tuple(x) for x in leaf['owners']]
    h = leaf.get('head', head)
    C.validate_forest(s, roots, owners, h, certified)
    b1 = C.Forest(s, roots, owners, h).lower()[0]
    b2 = exact_leaf(list(s.rows.items()), roots, owners, h)
    m = min(b1, b2)
    if claim is not None:
        assert floor10(b1) == claim['forest_floor'], (floor10(b1), claim)
        assert floor10(b2) == claim['leaf_floor'], (floor10(b2), claim)
        assert floor10(m) == claim['floor'], (floor10(m), claim)
    return m, b1, b2


def main():
    # frozen anchors
    assert T == (11 ** 19 - 1) // 10
    assert Coverage.FACTORS[(11, 18)] == ((T, 1),)
    direct = json.loads((HERE / 'bounds_iter.json').read_text())
    splits = json.loads((HERE / 'split_candidates.json').read_text())
    assert set(direct) == {str(F) for F in FIBERS}
    assert set(splits) <= {str(F) for F in FIBERS}
    report = dict(direct={}, splits={}, closures=[], all_closed=True)
    for F in FIBERS:
        rows = [(11, 18), (T, F)]
        s = state(rows)
        assert s.base <= B
        rec = direct[str(F)]
        roots = rec['roots']
        # D is completely factored: roots with exact valuations
        vals = {}
        for q in roots:
            e = 0
            t = s.D
            while t % q == 0:
                t //= q
                e += 1
            assert e >= 1, q
            vals[q] = e
        assert prod(q ** vals[q] for q in roots) == s.D, F
        m, b1, b2 = check_leaf(s, rec, head=75, claim=rec)
        assert m <= B, (F, 'unexpected closure')
        assert not rec['closes']
        report['direct'][str(F)] = dict(owners=len(rec['owners']),
                                        floor=floor10(m),
                                        forest_floor=floor10(b1),
                                        leaf_floor=floor10(b2),
                                        D_digits=len(str(s.D)),
                                        X_digits=len(str(s.X)))
        print(f'PASS direct F={F}: owners={len(rec["owners"])} floor={floor10(m)} '
              f'(D fully factored, strictly < B)', flush=True)
        # nested split trials (recorded only for the three largest-root fibers)
        recs = []
        for sp in splits.get(str(F), {}).get('splits', []):
            z = int(sp['z'])
            c = sp['c']
            assert certified(z) and s.D % z == 0 and z not in s.rows and z not in s.bad
            # c = valuation of D at z
            t = s.D
            cz = 0
            while t % z == 0:
                t //= z
                cz += 1
            assert cz == c
            f0 = 1
            while s.X * z ** f0 <= B:
                f0 += 1
            assert f0 == sp['f0']
            need = {}
            for f in range(c, f0):
                if not s.possible(z, f, c):
                    continue
                s2 = C.State([(11, 18), (T, F), (z, f)])
                if s2.conflict:
                    continue
                need[str(f)] = ('trivial' if s2.base > B else 'leaf')
            kids = sp['children']
            assert set(kids) == set(need), (F, len(str(z)), sorted(kids), sorted(need))
            for f, leaf in kids.items():
                if need[f] == 'trivial':
                    assert leaf == 'trivial-base'
                    continue
                s2 = C.State([(11, 18), (T, F), (z, int(f))])
                m2, _, _ = check_leaf(s2, leaf, claim=leaf)
                assert leaf['closes'] == (m2 > B)
            closed = all(v == 'trivial-base' or v['closes'] for v in kids.values())
            recs.append(dict(z_digits=len(str(z)), c=c, f0=f0,
                             children=len(kids), closed=closed,
                             unclosed=[int(f) for f, v in kids.items()
                                       if v != 'trivial-base' and not v['closes']],
                             best_floor=max([v['floor'] for v in kids.values()
                                             if isinstance(v, dict)] or [0])))
            print(f'  split z({len(str(z))}d): f0={f0} children={len(kids)} '
                  f'closed={closed} unclosed={recs[-1]["unclosed"]}', flush=True)
        report['splits'][str(F)] = recs
        if not any(r['closed'] for r in recs):
            report['all_closed'] = False
    (HERE / 'verification.json').write_text(json.dumps(report, indent=1,
                                                       sort_keys=True) + '\n',
                                            encoding='utf-8')
    print('VERIFY PASS: 6 direct leaves < 10^2400 and all recorded split trials '
          'reproduce; no fiber closed')


if __name__ == '__main__':
    main()
