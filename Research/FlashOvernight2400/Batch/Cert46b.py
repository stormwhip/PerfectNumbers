"""(19,46) q^6: close cells with new single-owner roots from unfactored cyclotomic residues.

Generalised builder: NEWROOTS maps a block name to newly discovered prime factors
(dividing the block residue after every bank prime and every <=10^6 prime is stripped).
Each root is admitted only if it is not already a graph vertex/owner child and its
primality proof is available (prime64 <=2^64, or an ECPP chain in certs/ecpp_extra.json).
"""
import sys, json, time
from pathlib import Path

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
sys.set_int_max_str_digits(0)
import Other46 as O
C, B = O.C, O.B
HEAD = 32
CERT = REPO / 'Research/FlashOvernight2400/Batch/certs'

# block -> list of newly discovered prime factors (discovery: BlockFactor3.py / factorint)
NEWROOTS = {
    'Phi9(A6)': [2407411228985465580231989285330198788920086538906549404740660309619304026118108309540742593643,
                 2613727891, 2633810677278651019],
    'Phi9(Dp)': [368163092657791,
                 484151364683512012696843692885167108020037064379075395433400341],
    'Phi15(Dp)': [825142982773111, 12570642734131,
                  3513236726396476678474644585143022992316092267765617517781279309934743881909701],
}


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


def load_ecpp():
    sys.path.insert(0, str(REPO / 'Research/NightSevenForest/Release'))
    import PrimeCheck as pc
    book = {}
    for p in sorted(CERT.glob('ecpp_*.json')):
        try:
            d = json.loads(p.read_text())
        except Exception:
            continue
        if isinstance(d, dict):
            for k, v in d.items():
                if isinstance(v, list):
                    book[k] = v
    return book, pc


def blocks_of(f, g):
    out = []
    for d in range(2, f + 2):
        if (f + 1) % d == 0:
            out.append(f'Phi{d}(A6)')
    for d in range(2, g + 2):
        if (g + 1) % d == 0:
            out.append(f'Phi{d}(Dp)')
    return out


def main():
    book, pc = load_ecpp()
    vs, ee, ck = O.extras()
    vset = set(vs)

    def prime(n):
        if n < 2 ** 64:
            return prime64(n)
        if str(n) in book:
            cur = n
            for row in book[str(n)]:
                assert row[0] == cur
                cur = pc.level(*row)
            return pc.prime64(cur)
        # frozen-bank certificate for labels already in the owner graph
        if n in vset:
            return ck(n)
        return False

    forest = json.loads((REPO / 'Research/DualKeyBreakthrough2400/F/Forest238.json').read_text())
    opens = sorted([list(map(int, k.split(','))) for k, v in forest.items() if v[0] == 'open'])
    opens = [(f, g) for f, g in opens]
    out = {}
    for f, g in opens:
        blocks = blocks_of(f, g)
        cand = [r for blk in blocks for r in NEWROOTS.get(blk, [])]
        if not cand:
            continue
        st = C.State([(19, 46), (O.q, 6), (O.g0, f), (O.D, g)])
        rr, ed = O.graph(st, vs, ee, 1)
        old = C.Forest(st, rr, ed, HEAD).lower()[0]
        rrset, own = set(rr), {a for a, b in ed}
        add, detail = [], []
        for r in cand:
            a = 0
            t = st.D
            while t % r == 0:
                t //= r
                a += 1
            status = ('not-in-D' if a <= 0 else
                      'already-root' if r in rrset else
                      'owner-child' if r in own else
                      'scope' if (r in st.rows or r in st.bad) else
                      'ADDED' if prime(r) else 'uncertified')
            detail.append(dict(prime=str(r), bits=r.bit_length(), vD=a, status=status))
            if status == 'ADDED':
                add.append(r)
        rec = dict(cell=[f, g], blocks=blocks, detail=detail,
                   new_roots=[str(r) for r in add],
                   floor_before=len(str(old)) - 1, closed=False)
        if add:
            rr2 = sorted(rrset | set(add))
            C.validate_forest(st, rr2, ed, HEAD, prime)
            new = C.Forest(st, rr2, ed, HEAD).lower()[0]
            rec.update(floor_after=len(str(new)) - 1, closed=new > B,
                       bound_digits=len(str(new)), head=HEAD)
            print(f'cell {f},{g} +{len(add)} roots: floor {rec["floor_before"]} -> '
                  f'{rec["floor_after"]} closed={rec["closed"]}', flush=True)
        else:
            print(f'cell {f},{g}: no certified new root', flush=True)
        out[f'{f},{g}'] = rec
    cert = dict(baseline='4793cb5a3b215cb25e11f051a7e8c4a1281b7575', key=[19, 46],
                first_value=6,
                scope='q^6 fibre cells (v_A6, v_Dp); unconditional forest lower bound',
                method=('new single-owner roots: prime factors of phi_d(A6)/phi_d(Dp) residues '
                        'after stripping all frozen-bank and <=1e6 primes; Compose.Forest replay'),
                prime_proof='r<2^64 deterministic MR; r>2^64 ECPP rows replayed by PrimeCheck.level',
                cells=out,
                note='each closed cell is an exact (v_A6,v_Dp) pair excluded; closed cells are disjoint '
                     'and reduce the 57-cell q^6 residual by the closed count (not additive with q^10/q^12 strata)')
    (CERT / 'cert46_q6_cells.json').write_text(json.dumps(cert, indent=1))
    nclosed = sum(1 for r in out.values() if r['closed'])
    print('cert written; cells touched', len(out), 'closed', nclosed)


if __name__ == '__main__':
    assert __debug__
    main()
