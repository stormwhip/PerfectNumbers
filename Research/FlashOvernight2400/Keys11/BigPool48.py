"""Enlarged donor pool (Slim + frozen (11,48) forests/second packets + NightSevenForest root-11)
grafted on the last stubborn (11,48) cells; if the bound exceeds B write a head certificate."""
import sys, json, gzip, glob, time
from pathlib import Path
H = Path(__file__).resolve().parent
R = H.parents[2]
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight31Two'))
import Cell48
from Cell48 import C, T, B, K
from FastForest import FastForest

F13 = R / 'Research/AstraFinalAfternoon2400/ElevenThirteen'
SLIM = R / 'Research/UnifiedEvening2400/B/Slim'
NSF = R / 'Research/NightSevenForest/Release'


def leaves(obj, out):
    if isinstance(obj, dict):
        if 'roots' in obj and ('owners' in obj or 'edges' in obj):
            own = obj.get('owners') or obj.get('edges') or []
            if isinstance(own, dict):
                out += [(int(q), int(z)) for q, z in own.items()]
            else:
                out += [(int(q), int(z)) for q, z in own]
        for v in obj.values():
            leaves(v, out)
    elif isinstance(obj, list):
        for v in obj:
            leaves(v, out)


def build_pool():
    edges = []
    for p in sorted(SLIM.glob('F*.json.gz')):
        d = json.load(gzip.open(p))
        edges += [(int(q), int(z)) for q, z in d['edges']]
    d = json.loads(gzip.decompress((F13 / 'Forests.json.gz').read_bytes()))
    item = d['rows']['11:48']
    for leaf in item.values():
        leaves(leaf, edges)
    for p in sorted(F13.glob('Second-11-48-*.json.gz')):
        dd = json.loads(gzip.decompress(p.read_bytes()))
        leaves(dd['row']['tree'], edges)
    for p in sorted(glob.glob(str(NSF / 'Forest*.json.gz'))):
        dd = json.loads(gzip.decompress(open(p, 'rb').read()))
        for row in dd.get('rows', []):
            if row.get('p') == 11:
                leaves(row, edges)
    seen = set()
    uniq = []
    for q, z in edges:
        if q in seen or q == z or q < 3 or q % 2 == 0 or z % 2 == 0:
            continue
        seen.add(q)
        uniq.append((q, z))
    adj = {}
    for q, z in uniq:
        adj.setdefault(z, []).append(q)
    return adj, len(uniq)


def graft(P, adj):
    s = C.State(P)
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
    return s, roots, [(q, z) for z, qs in kids.items() for q in qs]


def main():
    sys.set_int_max_str_digits(0)
    f, h = int(sys.argv[1]), int(sys.argv[2])
    t0 = time.time()
    adj, n = build_pool()
    print('pool edges', n, 'parents', len(adj), 'sec', round(time.time() - t0, 1), flush=True)
    s, roots, edges = graft([(11, 48), (T, f), (K[f], h)], adj)
    print('roots', len(roots), 'edges', len(edges), flush=True)
    ff = FastForest(s, roots, edges, 96)
    v, mark = ff.lower()
    print('cell', f, h, 'floor', len(str(v)) - 1, 'CLOSED' if v > B else 'open',
          'sec', round(time.time() - t0, 1), flush=True)
    if v > B:
        (H / 'Work' / f'bigpool_{f}_{h}.json').write_text(json.dumps(
            dict(f=f, h=h, head=96, roots=roots, owners=[[q, z] for q, z in edges],
                 floor=len(str(v)) - 1), separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
