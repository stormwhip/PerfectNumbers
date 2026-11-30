"""(19,46) q^6: certificate builder for cell closures via newly factored cyclotomic roots.

For a cell (f,g) the exact fixed prefix X = 19^46 q^6 A6^f Dp^g gives state s with
base = X*D | N.  Any prime r | D that is not already a graph vertex is admissible as an
added single-owner forest root: Compose.Forest.node(r, v_r(D)) is a rigorous lower bound
(the DP minimum contains the true-exponent candidate), so the forest bound strictly
increases.  Every r > 2^64 gets an ECPP chain (EcppGen) that the verifier replays with
PrimeCheck.level down to a 64-bit prime.

Discovery run (needs sympy for EcppGen): plain python, not -I -S.
"""
import sys, json, time
from pathlib import Path

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
sys.set_int_max_str_digits(0)
import Other46 as O
C, B = O.C, O.B

HEAD = 32

# fully factored block residuals (from FactBlocks2.py / sympy factorint, re-proved below)
BLOCK_FACTORS = {
    'Phi3(A6)': [6178321032536137, 272613202911543519588950503],
    'Phi5(A6)': [63623941726428268571, 29711130122232758625434665045438309075310135289751],
    'Phi7(Dp)': [9654017529517339483, 3258984991506485249, 613364023000062569848950121,
                 28526034904425101355388007],
    'Phi9(Dp)': [6543451, 368163092657791,
                 484151364683512012696843692885167108020037064379075395433400341],
    'Phi15(Dp)': [825142982773111, 12570642734131,
                  3513236726396476678474644585143022992316092267765617517781279309934743881909701],
}
# cell -> blocks appearing in sigma(A6^f) sigma(Dp^g)
def blocks_of(f, g):
    out = []
    for d in range(2, f + 2):
        if (f + 1) % d == 0:
            out.append(f'Phi{d}(A6)')
    for d in range(2, g + 2):
        if (g + 1) % d == 0:
            out.append(f'Phi{d}(Dp)')
    return out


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
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def build_prime_book():
    """Generate ECPP chains for the >2^64 candidate primes (discovery side)."""
    sys.path.insert(0, str(REPO / 'Research/NightSevenForest/Release'))
    sys.path.insert(0, str(REPO / 'Research/AstraFinalAfternoon2400/Overnight31Two'))
    import PrimeCheck as pc
    import EcppGen
    cands = sorted({r for lst in BLOCK_FACTORS.values() for r in lst})
    book = {}
    for r in cands:
        if r < 2 ** 64:
            assert prime64(r), r
            continue
        t0 = time.time()
        rows = EcppGen.make_chain(r, maxdepth=80)
        print('ECPP', r.bit_length(), 'bits', 'rows', None if rows is None else len(rows),
              round(time.time() - t0, 1), 's', flush=True)
        if rows is None:
            continue
        cur = r
        for row in rows:
            assert row[0] == cur
            cur = pc.level(*row)
        assert pc.prime64(cur)
        book[str(r)] = rows
    return book


def validate_prime_factory(book):
    sys.path.insert(0, str(REPO / 'Research/NightSevenForest/Release'))
    import PrimeCheck as pc

    def prime(n):
        if n < 2 ** 64:
            return prime64(n)
        if str(n) not in book:
            return False
        cur = n
        for row in book[str(n)]:
            assert row[0] == cur
            cur = pc.level(*row)
        return pc.prime64(cur)
    return prime


def main():
    t00 = time.time()
    book = build_prime_book()
    prime = validate_prime_factory(book)
    vs, ee, ck = O.extras()
    vset = set(vs)
    out = {}
    for f, g in [(2, 14), (2, 26), (4, 18), (16, 6)]:
        st = C.State([(19, 46), (O.q, 6), (O.g0, f), (O.D, g)])
        rr, ed = O.graph(st, vs, ee, 1)
        old = C.Forest(st, rr, ed, HEAD).lower()[0]
        own_children = {a for a, b in ed}
        rrset = set(rr)
        add = []
        detail = []
        for blk in blocks_of(f, g):
            for r in BLOCK_FACTORS.get(blk, []):
                a = 0
                t = st.D
                while t % r == 0:
                    t //= r
                    a += 1
                status = None
                if a <= 0:
                    status = 'not-in-D'
                elif r in rrset:
                    status = 'already-root'
                elif r in own_children:
                    status = 'owner-child'
                elif r in st.rows or r in st.bad:
                    status = 'scope'
                elif not prime(r):
                    status = 'uncertified'
                else:
                    status = 'ADDED'
                    add.append(r)
                detail.append(dict(block=blk, prime=str(r), bits=r.bit_length(), vD=a, status=status))
        if not add:
            print(f'cell {f},{g}: no new usable root', flush=True)
            out[f'{f},{g}'] = dict(cell=[f, g], new_roots=[], floor_before=len(str(old)) - 1,
                                   detail=detail, closed=False)
            continue
        rr2 = sorted(rrset | set(add))
        C.validate_forest(st, rr2, ed, HEAD, prime)
        F = C.Forest(st, rr2, ed, HEAD)
        new = F.lower()[0]
        print(f'cell {f},{g}: +{len(add)} roots, floor {len(str(old))-1} -> {len(str(new))-1}, '
              f'closed={new > B}', flush=True)
        out[f'{f},{g}'] = dict(cell=[f, g], new_roots=[str(r) for r in add],
                               new_root_bits=[r.bit_length() for r in add],
                               floor_before=len(str(old)) - 1, floor_after=len(str(new)) - 1,
                               closed=new > B, bound_bits=new.bit_length(),
                               head=HEAD, detail=detail)
    cert = dict(baseline='4793cb5a3b215cb25e11f051a7e8c4a1281b7575',
                key=[19, 46], first_value=6,
                scope='v_19(N)=46, v_q(N)=6 (q=sigma(19^46)); cells (v_A6, v_Dp) unconditional forest',
                method='new single-owner roots from fully factored cyclotomic blocks; Compose.Forest',
                ecpp_book=book,
                prime_proof=('r<2^64: deterministic Miller-Rabin (bases 2,325,9375,28178,450775,'
                             '9780504,1795265022); r>2^64: ECPP rows replayed by PrimeCheck.level'),
                cells=out,
                note='closed cell = forest lower bound > 10^2400; layers are independent, not additive')
    (REPO / 'Research/FlashOvernight2400/Batch/certs/cert46_cells.json').write_text(
        json.dumps(cert, indent=1))
    print('certs written; seconds', round(time.time() - t00, 1))


if __name__ == '__main__':
    assert __debug__
    main()
