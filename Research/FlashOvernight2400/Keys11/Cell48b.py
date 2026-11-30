"""Efficient graft: build parent->children adjacency once, BFS from roots, evaluate with FastForest.

Usage:
  python Cell48b.py pool            # report pool stats
  python Cell48b.py one f h [poolname] [head]
  python Cell48b.py batch           # all residual cells, multiprocessing
"""
import sys, json, gzip, time
from pathlib import Path
H = Path(__file__).resolve().parent
B_DIR = H.parents[1] / 'DualKeyBreakthrough2400/B'
sys.path.insert(0, str(B_DIR))
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight31Two'))
from Heads1148 import C, T, B, K
from FastForest import FastForest

REM = {12: [2,4,6,8,10,12,14,16,18,20,22,24,26,28,30],
       16: [2,4,6,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42,46]}
_pool = {}


def pool(name='slim'):
    if name in _pool:
        return _pool[name]
    if name == 'slim':
        SLIM = H.parents[1] / 'UnifiedEvening2400/B/Slim'
        edges = []
        ecpp = {}
        for p in sorted(SLIM.glob('F*.json.gz')):
            d = json.load(gzip.open(p))
            edges += [(int(q), int(z)) for q, z in d['edges']]
            for k, v in d.get('ecpp', {}).items():
                ecpp.setdefault(str(k), v)
    elif name == 'big':
        d = json.loads(gzip.decompress((H / 'pool11.json.gz').read_bytes()))
        edges, ecpp = d['edges'], d['ecpp']
    else:
        raise SystemExit('unknown pool ' + name)
    adj = {}
    for q, z in edges:
        adj.setdefault(z, []).append(q)
    _pool[name] = (adj, ecpp)
    return _pool[name]


def graft(P, poolname='slim', head=96):
    s = C.State(P)
    adj, ecpp = pool(poolname)
    roots = sorted(y for y in adj if s.D % y == 0 and y not in s.rows and y not in s.bad)
    seen = set(roots)
    kids = {}
    stack = list(roots)
    while stack:
        z = stack.pop()
        for q in adj.get(z, ()):
            if q in seen or q in s.rows or q in s.bad:
                continue
            seen.add(q)
            kids.setdefault(z, []).append(q)
            stack.append(q)
    edges = [(q, z) for z, qs in kids.items() for q in qs]
    return s, roots, edges, head


def evaluate(P, poolname='slim', head=96):
    s, roots, edges, head = graft(P, poolname, head)
    ff = FastForest(s, roots, edges, head)
    v, mark = ff.lower()
    return v, mark, ff, (s, roots, edges, head)


def work(item):
    sys.set_int_max_str_digits(0)
    sys.path.insert(0, str(H))
    f, h, poolname, head = item
    import Cell48b as M
    try:
        v, mark, ff, info = M.evaluate([(11, 48), (M.T, f), (M.K[f], h)], poolname, head)
        return (f, h, len(str(v)) - 1, v > 10 ** 2400, len(info[1]), len(info[2]), None)
    except Exception as e:
        return (f, h, None, False, 0, 0, f'{type(e).__name__}: {e}')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    args = sys.argv[1:]
    if args and args[0] == 'pool':
        for name in ('slim', 'big'):
            adj, ecpp = pool(name)
            print(name, 'parents', len(adj), 'edges', sum(len(v) for v in adj.values()), 'ecpp', len(ecpp))
    elif args and args[0] == 'one':
        f, h = int(args[1]), int(args[2])
        poolname = args[3] if len(args) > 3 else 'slim'
        head = int(args[4]) if len(args) > 4 else 96
        t0 = time.time()
        v, mark, ff, info = evaluate([(11, 48), (T, f), (K[f], h)], poolname, head)
        print('cell', f, h, poolname, 'head', head, 'floor', len(str(v)) - 1,
              '>B', v > B, 'roots', len(info[1]), 'edges', len(info[2]),
              'sec', round(time.time() - t0, 1), flush=True)
    elif args and args[0] == 'batch':
        import multiprocessing as mp
        poolname = args[1] if len(args) > 1 else 'slim'
        head = int(args[2]) if len(args) > 2 else 96
        out = {}
        items = [(f, h, poolname, head) for f in (12, 16) for h in REM[f]]
        with mp.Pool(6) as pl:
            for f, h, fl, ok, nr, ne, err in pl.imap_unordered(work, items):
                out[f'{f}:{h}'] = dict(floor=fl, closed=ok, roots=nr, edges=ne, err=err,
                                       pool=poolname, head=head)
                (H / f'assess48_{poolname}_{head}.json').write_text(
                    json.dumps(out, indent=1, sort_keys=True) + '\n')
                print(f, h, fl, 'CLOSED' if ok else (err or 'open'), flush=True)
        print('SUMMARY', sum(1 for v in out.values() if v['closed']), 'of', len(out), flush=True)
