"""Frozen-source adapters for the two independent key slices; read-only."""
from functools import cache
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
if '--repo' in sys.argv:
    i=sys.argv.index('--repo')
    REPO=Path(sys.argv[i+1]).resolve()
    del sys.argv[i:i+2]
else:
    REPO=next((p for p in HERE.parents if (p/'Research/FlashOvernight2400').is_dir()),
              HERE.parents[1] / 'run_overnight/20261201T045645Z/repo')
# python -I omits the script directory; permit explicitly bundled sibling modules only.
R = REPO / 'Research'
K30 = R / 'FlashOvernight2400/Keys1930'
K46 = R / 'FlashOvernight2400/Batch'
for p in (K30, R/'Conserved2400/C/Phase2', R/'FinalNight2400/TenNext',
          R/'FinalNight2400/Ten', R/'AstraFinalAfternoon2400/Overnight31Two',
          R/'Nov25/Compose', R/'RootFiveNext'):
    sys.path.insert(0, str(p))
sys.set_int_max_str_digits(0)
import Lib as L
import Other46 as O
C = L.C
pc = L.pc
B = L.B

def load(path):
    return json.loads(path.read_bytes())

@cache
def frozen46():
    vs, edges, ck = O.extras()
    cert = load(K46/'certs/cert46_q6_closed.json')
    bank = {int(k):v for k,v in cert['ecpp'].items()}
    vs = sorted(set(vs) | {int(y['r']) for x in cert['closedCells'] for y in x['newRoots']})
    @cache
    def prime(n):
        if n in bank:
            return ecpp(n, bank[n])
        return ck(n)
    return vs, edges, prime

@cache
def slices(key):
    if key == 30:
        return {r['key']: r for r in load(K30/'Residual.json')['cells']}
    cert = load(K46/'certs/cert46_q6_closed.json')
    table = load(R/'DualKeyBreakthrough2400/F/Forest238.json')
    vs,es,_ = frozen46()
    out = {}
    for f,g in cert['openCellsRemaining']:
        rows = [(19,46),(O.q,6),(O.g0,f),(O.D,g)]
        s = C.State(rows)
        rr,ed = O.graph(s,vs,es,1)
        name = f'{f}_{g}'
        out[name] = dict(rows=rows,roots=rr,owners=ed,head=32,
                         total_bits=table[f'{f},{g}'][1]*3322//1000)
    return out

def ecpp(n, rows):
    assert n >= 2**64 and rows
    for row in rows:
        assert row[0] == n
        n = pc.level(*row)
    assert n < 2**64 and pc.prime64(n)
    return True

@cache
def bank():
    from EmitGraph import emitgraph
    a,b,pa = frozen46()
    c,d,pb = emitgraph(24, 'brace')
    a,c = set(a),set(c)
    @cache
    def prime(n):
        if n < 2**64:
            return pc.prime64(n)
        return pa(n) if n in a else pb(n) if n in c else False
    return a|c, sorted(set(b)|set(d)), prime

def graph(s, base, labels, hints):
    """Root from actual divisibility, preserve prior parents where possible."""
    from collections import defaultdict
    base_roots = set(map(int,base['roots']))
    base_edges = [tuple(map(int,ed)) for ed in base['owners']]
    bad = set(s.bad)|set(s.rows)
    labels = set(labels) | base_roots | {a for a,b in base_edges}
    rr = sorted(p for p in labels-bad if s.D % p == 0)
    adj = defaultdict(list)
    for a,b in base_edges + list(hints):
        if a not in bad and b not in bad:
            adj[b].append(a)
    queue = list(rr)
    seen = set(rr)
    ed = []
    for p in queue:
        for c in adj[p]:
            if c not in seen:
                seen.add(c)
                queue.append(c)
                ed.append([c,p])
    return rr,ed
