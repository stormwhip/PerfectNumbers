"""Fast (11,48) cell exploration: graft donor edges, evaluate bound, report floor.

Discovery only: FastForest mirrors Compose.Forest semantics for empty-present,
one-Euler states; final certification re-runs Compose.Forest + exact_leaf.
"""
import sys, json, gzip
from pathlib import Path
from functools import cache
H = Path(__file__).resolve().parent
B_DIR = H.parents[1] / 'DualKeyBreakthrough2400/B'
sys.path.insert(0, str(B_DIR))
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight31Two'))
from Heads1148 import C, T, B, K
from FastForest import FastForest

SLIM = H.parents[1] / 'UnifiedEvening2400/B/Slim'
PACKS = ['F2','F8','F10','F18','F22','F28','F30']
_packs = {}
_pool = {}


def pack(src):
    if src not in _packs:
        _packs[src] = json.load(gzip.open(SLIM / (src + '.json.gz')))
    return _packs[src]


def pool(srcs=tuple(PACKS)):
    key = tuple(srcs)
    if key in _pool:
        return _pool[key]
    edges = {}
    for src in srcs:
        for q, z in pack(src)['edges']:
            edges.setdefault(q, z)
    _pool[key] = (list(edges.items()), set(edges), set(edges.values()))
    return _pool[key]


def graft(P, srcs=tuple(PACKS), head=96):
    s = C.State(P)
    edges0, childset, parentset = pool(srcs)
    vertices = childset | parentset | set(pack('F10')['roots'])
    roots = sorted(y for y in vertices if s.D % y == 0 and y not in s.rows and y not in s.bad)
    seen = set(roots); edges = []
    while True:
        new = [(q, z) for q, z in edges0 if z in seen and q not in seen
               and q not in s.rows and q not in s.bad]
        if not new:
            break
        edges += new
        seen.update(q for q, z in new)
    return s, roots, edges, head


def evaluate(P, srcs=tuple(PACKS), head=96, forest=None):
    s, roots, edges, head = graft(P, srcs, head) if forest is None else (forest[0], *forest[1:])
    ff = FastForest(s, roots, edges, head)
    v, mark = ff.lower()
    return v, mark, ff, (s, roots, edges, head)


def hexgap(v):
    # number of decimal digits still missing to B
    if v > B:
        return -len(str(v // B))
    k = len(str(v)) - 1
    return len(str(B)) - (k + 1) + 1


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    args = sys.argv[1:]
    if args and args[0] == 'head':
        f = int(args[1]); hs = [int(x) for x in args[2:]] or [96, 256, 512]
        s, roots, edges, _ = graft([(11,48),(T,f)])
        print('roots', len(roots), 'edges', len(edges), flush=True)
        for head in hs:
            ff = FastForest(s, roots, edges, head)
            v, mark = ff.lower()
            print('head', head, 'floor', len(str(v)) - 1, 'mark', mark, flush=True)
    elif args and args[0] == 'cell':
        f = int(args[1]); h = int(args[2]); head = int(args[3]) if len(args) > 3 else 96
        r = K[f]
        t0 = __import__('time').time()
        v, mark, ff, info = evaluate([(11,48),(T,f),(r,h)], head=head)
        print('cell', f, h, 'head', head, 'floor', len(str(v)) - 1, 'gap', hexgap(v),
              'roots', len(info[1]), 'edges', len(info[2]), 'sec', round(__import__('time').time()-t0, 1), flush=True)
