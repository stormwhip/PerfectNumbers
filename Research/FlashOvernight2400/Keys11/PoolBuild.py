"""Build a universal root-11 donor edge pool + ECPP book from frozen forest packs (discovery only)."""
import sys, json, gzip, glob
from pathlib import Path
H = Path(__file__).resolve().parent
R = H.parents[2]


def load(p):
    raw = Path(p).read_bytes()
    return json.loads(gzip.decompress(raw) if str(p).endswith('.gz') else raw)


def num(x):
    return int(x)


def harvest(obj, edges, ecpp, pfilter=None, pkey=None):
    if isinstance(obj, dict):
        if 'roots' in obj and ('owners' in obj or 'edges' in obj):
            own = obj.get('owners') or obj.get('edges') or []
            if isinstance(own, dict):
                pairs = [(num(q), num(z)) for q, z in own.items()]
            else:
                pairs = [(num(q), num(z)) for q, z in own]
            for q, z in pairs:
                edges.append((q, z))
        if 'ecpp' in obj and isinstance(obj['ecpp'], dict):
            for k, v in obj['ecpp'].items():
                if isinstance(v, list) and v:
                    ecpp.setdefault(str(k), v)
        for k, v in obj.items():
            if k in ('ecpp',):
                continue
            harvest(v, edges, ecpp, pfilter, pkey)
    elif isinstance(obj, list):
        for v in obj:
            harvest(v, edges, ecpp, pfilter, pkey)


def root11_rows(files):
    """rows-format packs: keep only rows with p=11."""
    edges = []
    ecpp = {}
    for p in files:
        d = load(p)
        if not isinstance(d, dict):
            continue
        rows = d.get('rows')
        if isinstance(rows, list):
            for row in rows:
                if row.get('p') == 11:
                    harvest(row, edges, ecpp)
        elif isinstance(rows, dict):
            for key, item in rows.items():
                if key.startswith('11:'):
                    harvest(item, edges, ecpp)
        if isinstance(d.get('ecpp'), dict):
            for k, v in d['ecpp'].items():
                ecpp.setdefault(str(k), v)
    return edges, ecpp


def main():
    edges = []
    ecpp = {}
    slim = sorted((H.parents[1] / 'UnifiedEvening2400/B/Slim').glob('F*.json.gz'))
    for p in slim:
        d = load(p)
        edges += [(num(q), num(z)) for q, z in d['edges']]
        for k, v in d.get('ecpp', {}).items():
            ecpp.setdefault(str(k), v)
    print('after slim', len(edges), len(ecpp), flush=True)
    # ElevenThirteen + Overnight1116/1118 packets: all roots/owners in nested or leaf shapes
    e13 = sorted(glob.glob(str(R/'Research/AstraFinalAfternoon2400/ElevenThirteen/*.json.gz')))
    e13 = [p for p in e13 if 'Forests.json.gz' in p or 'Second-' in p or 'Price48Depth' not in p]
    for p in e13:
        d = load(p)
        harvest(d, edges, ecpp)
    print('after ElevenThirteen', len(edges), len(ecpp), flush=True)
    # NightSevenForest root-11 rows
    nsf = sorted(glob.glob(str(R/'Research/NightSevenForest/Release/Forest*.json.gz'))) + \
        sorted(glob.glob(str(R/'Research/NightSevenForest/Release/Split*.json.gz')))
    e2, c2 = root11_rows(nsf)
    edges += e2
    for k, v in c2.items():
        ecpp.setdefault(k, v)
    print('after NightSevenForest(root11)', len(edges), len(ecpp), flush=True)
    # Session20261126 root-11 packs
    sess = sorted(glob.glob(str(R/'Research/Session20261126/*11x*.json.gz'))) + \
        [str(R/'Research/Session20261126/Tree11x210.json.gz')]
    for p in sess:
        d = load(p)
        if d.get('p') == 11:
            harvest(d, edges, ecpp)
        elif 'rows' in d:
            e3, c3 = root11_rows([p])
            edges += e3
            for k, v in c3.items():
                ecpp.setdefault(k, v)
    print('after Session20261126(root11)', len(edges), len(ecpp), flush=True)
    # dedupe exact pairs, keep order
    seen = set()
    uniq = []
    for q, z in edges:
        if q in seen or q == z or q < 3 or z < 3 or q % 2 == 0 or z % 2 == 0:
            continue
        seen.add(q)
        uniq.append((q, z))
    out = dict(edges=uniq, ecpp=ecpp)
    (H / 'pool11.json.gz').write_bytes(gzip.compress(
        json.dumps(out, separators=(',', ':')).encode(), mtime=0))
    print('FINAL edges', len(uniq), 'unique children; ecpp', len(ecpp), 'parents', len({z for q, z in uniq}), flush=True)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
