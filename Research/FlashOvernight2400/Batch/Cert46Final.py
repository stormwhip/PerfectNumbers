"""(19,46) q^6: FINAL certificate for the cells closed by new single-owner roots.

For every closed cell (v_A6=f, v_Dp=g):
  * exact state rows [(19,46),(q,6),(A6,f),(Dp,g)] and D = nonsupport(sigma_odd(X), X);
  * each new root r: exact valuation v_r(D), primality proof (deterministic MR for r<2^64,
    embedded ECPP rows for r>2^64, replayed by PrimeCheck.level);
  * Compose.Forest(st, roots+new, owners, head=32).lower() > 10^2400.

Writes certs/cert46_q6_closed.json (self-contained: includes the ECPP rows used).
Discovery/additive builder; run with -I -S -B (stdlib only).
"""
import sys, json
from pathlib import Path

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
sys.set_int_max_str_digits(0)
import Other46 as O
C, B = O.C, O.B
HEAD = 32
CERT = REPO / 'Research/FlashOvernight2400/Batch/certs'
OUT = CERT / 'cert46_q6_closed.json'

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
        return n in vset and ck(n)

    forest = json.loads((REPO / 'Research/DualKeyBreakthrough2400/F/Forest238.json').read_text())
    opens = sorted([list(map(int, k.split(','))) for k, v in forest.items() if v[0] == 'open'])
    closed_cells, used_ecpp = [], {}
    for f, g in opens:
        blocks = blocks_of(f, g)
        cand = [r for blk in blocks for r in NEWROOTS.get(blk, [])]
        if not cand:
            continue
        st = C.State([(19, 46), (O.q, 6), (O.g0, f), (O.D, g)])
        rr, ed = O.graph(st, vs, ee, 1)
        old = C.Forest(st, rr, ed, HEAD).lower()[0]
        rrset, own = set(rr), {a for a, b in ed}
        add = []
        for r in cand:
            a = 0
            t = st.D
            while t % r == 0:
                t //= r
                a += 1
            if a <= 0 or r in rrset or r in own or r in st.rows or r in st.bad:
                continue
            assert prime(r), r
            add.append((r, a))
        if not add:
            continue
        rr2 = sorted(rrset | {r for r, a in add})
        C.validate_forest(st, rr2, ed, HEAD, prime)
        new = C.Forest(st, rr2, ed, HEAD).lower()[0]
        rec = dict(cell=[f, g], rows=[[19, 46], [str(O.q), 6], [str(O.g0), f], [str(O.D), g]],
                   newRoots=[dict(r=str(r), bits=r.bit_length(), vD=a,
                                  proof=('prime64' if r < 2 ** 64 else 'ecpp')) for r, a in add],
                   floorBefore=len(str(old)) - 1, floorAfter=len(str(new)) - 1,
                   bound=len(str(new)), closed=new > B, head=HEAD)
        if new > B:
            closed_cells.append(rec)
            for r, a in add:
                if r >= 2 ** 64:
                    used_ecpp[str(r)] = book[str(r)]
        print(f"cell {f},{g}: +{len(add)} roots floor {rec['floorBefore']} -> "
              f"{rec['floorAfter']} closed={rec['closed']}", flush=True)
    open_left = sorted([f, g] for f, g in opens
                       if (f, g) not in {(a, b) for a, b in (c['cell'] for c in closed_cells)})
    cert = dict(
        baseline='4793cb5a3b215cb25e11f051a7e8c4a1281b7575', key=[19, 46], first_value=6,
        scope=('v_19(N)=46, q=sigma(19^46)=70169234660105574400577005075855017842743056666917902427141, '
               'v_q(N)=6 exactly; cells (v_A6, v_Dp) with A6=2247860239402417332211, '
               'Dp=1252106774386973'),
        method=('single-owner forest (Compose.Forest/validate_forest, head=32, frozen owner graph '
                'Other46.extras) plus newly discovered prime divisors of the cyclotomic blocks '
                'Phi_d(A6)/Phi_d(Dp) as extra roots; each new root with v_D(r)=1 (v=2 for some) '
                'adds r^2*sigma(r^2) instead of r to the rigorous lower bound'),
        openCellsBefore=len(opens), closedCount=len(closed_cells),
        openCellsAfter=len(open_left), openCellsRemaining=open_left,
        closedCells=closed_cells,
        ecpp=used_ecpp,
        primeProof=('r < 2^64: deterministic Miller-Rabin bases 2,325,9375,28178,450775,9780504,'
                    '1795265022; r > 2^64: embedded ECPP rows replayed by PrimeCheck.level down '
                    'to a 64-bit prime'),
        notClaimed=('the whole (19,46) key is NOT closed: q^6 residual is now %d cells and the '
                    'q^10 (560 alpha>=5 cells remain) and q^12 (222 linear layers) strata are '
                    'untouched by this certificate; strata are not additive' % len(open_left)),
    )
    OUT.write_text(json.dumps(cert, indent=1))
    print('FINAL cert: closed', len(closed_cells), 'open left', len(open_left),
          'ecpp chains', len(used_ecpp))


if __name__ == '__main__':
    assert __debug__
    main()
