"""Probe: richer certified emitter graph for the (19,46) q^6 fibre forest.

Read-only w.r.t. all frozen packets.  Builds the same state rows as
Conserved2400/C/Phase2/Other46.py but swaps in larger already-certified
ECPP banks (V3, Trace, Loop2..24, Mask, M230, Brace) as donor graph, and
reports whether the Compose.Forest lower bound improves / crosses B.
"""
import sys, time
from pathlib import Path
from math import prod
from functools import cache
HERE = Path(__file__).resolve().parent
C2 = HERE.parents[0].parent / 'Conserved2400' / 'C' / 'Phase2'
sys.path.insert(0, str(C2))
sys.set_int_max_str_digits(0)
import Other46 as O
from EmitGraph import emitgraph
from ECGraph import ecgraph

B = O.C.B
q, g0, g1, D = O.q, O.g0, O.g1, O.D
NNEW = O.NNEW


def bank(ext, mask):
    vs, es, old = emitgraph(ext, mask)
    return vs, es, old


def extras_rich(ext, mask):
    pack = O.json.loads((C2 / 'Q46.json').read_bytes())
    ec = pack['ec']
    edges = list(map(tuple, pack['edges']))
    vs, ee, prime = bank(ext, mask)
    labels = set(vs) | {NNEW} | set(pack['roots']) | {a for a, b in edges}

    @cache
    def ck(z):
        if str(z) in ec:
            v = z
            for row in ec[str(z)]:
                assert row[0] == v
                v = O.C.pc.level(*row)
            assert O.C.pc.prime64(v)
            return True
        return prime(z)
    return sorted(labels), sorted(set(ee) | set(edges)), ck


def ordinary_rich(f, g, ext=None, mask=False, head=32):
    st = O.C.State([(19, 46), (q, 6), (g0, f), (D, g)])
    assert not st.fixed_euler
    if st.conflict or st.base > B or st.S > 2 * st.X:
        return 'direct', None
    vs, ee, ck = extras_rich(ext, mask)
    rr, ed = O.graph(st, vs, ee, 1)
    O.C.validate_forest(st, rr, ed, head, ck)
    v = O.C.Forest(st, rr, ed, head).lower()[0]
    return ('closed' if v > B else 'open'), len(str(v)) - 1


if __name__ == '__main__':
    cells = [tuple(map(int, s.split(','))) for s in sys.argv[1:]]
    for cell in cells:
        t = time.time()
        r = ordinary_rich(*cell, ext=24, mask='brace')
        print(cell, r, round(time.time() - t, 2), flush=True)
