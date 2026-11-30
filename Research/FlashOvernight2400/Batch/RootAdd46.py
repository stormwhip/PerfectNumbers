"""(19,46) q^6: add newly factored certified prime roots to the forest and re-measure
Compose.Forest.lower.  Discovery side only; frozen modules are read-only.

New roots are prime divisors r of the cell's D that are NOT in the frozen graph vertex
set.  For such r with v_r(D)=a, node(r,a) >= r^f * nonsupport(sigma_odd(r,f),U) for the
first admissible plain f >= a; since the sigma output is untouched by U this is far
stronger than the single power r^a already present in base.
"""
import sys, json, time
from pathlib import Path
from math import gcd

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
sys.set_int_max_str_digits(0)
import Other46 as O

C, B = O.C, O.B
q, g0, g1, Dp = O.q, O.g0, O.g1, O.D

# primes discovered by FactorBlocks.py (sympy factorint), per cell
NEWF = {
    (10, 2): [1397443, 1458889129020514260109],
    (2, 14): [1684291885295430987429103095453740251826911],
    (2, 26): [1684291885295430987429103095453740251826911],
    (16, 6): [550490909312550955398918058868286796664687405261375770852926125520095364806290498909634149],
    (4, 18): [63527827681, 1890339211523264635033122669137198946988382507748633152072584331715821],
    (16, 16): [],
}
HEAD = 32


def primecheck_factory():
    """prime(q) accepting 64-bit deterministic test + ECPP rows we generated."""
    sys.path.insert(0, str(REPO / 'Research/NightSevenForest/Release'))
    import PrimeCheck as pc
    book = {}

    def prime(n):
        if n < 2 ** 64:
            return pc.prime64(n)
        if str(n) in book:
            cur = n
            for row in book[str(n)]:
                assert row[0] == cur
                cur = pc.level(*row)
            return pc.prime64(cur)
        return False
    return prime, book, pc


def main():
    prime, book, pc = primecheck_factory()
    gen = None
    out = {}
    for f, g in [(16, 16), (10, 2), (4, 18), (16, 6), (2, 14), (2, 26)]:
        st = C.State([(19, 46), (q, 6), (g0, f), (Dp, g)])
        vs, ee, ck = O.extras()
        vset = set(vs)
        rr, ed = O.graph(st, vs, ee, 1)
        C.validate_forest(st, rr, ed, HEAD, ck)
        base = C.Forest(st, rr, ed, HEAD).lower()[0]
        print(f"=== cell {f},{g} Ddig={len(str(st.D))} base_floor={len(str(base))-1} "
              f"roots={len(rr)} owners={len(ed)}", flush=True)
        add = []
        for r in NEWF[(f, g)]:
            a = 0
            t = st.D
            while t % r == 0:
                t //= r
                a += 1
            ok_scope = (r not in st.rows and r not in st.bad)
            inrr = r in set(rr)
            inEdges = any(r == a2 for a2, b2 in ed)
            print(f"  cand r bits={r.bit_length()} v_D={a} in_roots={inrr} "
                  f"in_owners_child={inEdges} scope_ok={ok_scope}", flush=True)
            if a <= 0 or inrr or inEdges or not ok_scope:
                continue
            if r >= 2 ** 64 and str(r) not in book:
                if gen is None:
                    sys.path.insert(0, str(REPO / 'Research/AstraFinalAfternoon2400/Overnight31Two'))
                    import EcppGen
                    gen = EcppGen
                t0 = time.time()
                rows = gen.make_chain(r)
                book[str(r)] = rows
                print(f"    ECPP chain rows={len(rows)} in {round(time.time()-t0,1)}s", flush=True)
            assert prime(r), r
            add.append(r)
        if not add:
            print("  no new roots", flush=True)
            continue
        rr2 = sorted(set(rr) | set(add))
        C.validate_forest(st, rr2, ed, HEAD, prime)
        F = C.Forest(st, rr2, ed, HEAD)
        v = F.lower()[0]
        print(f"  NEW lower floor={len(str(v))-1} closed={v > B} roots+={len(add)}", flush=True)
        out[f"{f},{g}"] = dict(new_roots=add, floor_before=len(str(base)) - 1,
                               floor_after=len(str(v)) - 1, closed=v > B)
    (REPO / 'Research/FlashOvernight2400/Batch/roots46_out.json').write_text(json.dumps(out, indent=1))
    print("welch chains", len(book))


if __name__ == '__main__':
    assert __debug__
    main()
