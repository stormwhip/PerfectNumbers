"""Build the (7,18) donor edge pool from frozen root-7 forest packets (discovery only)."""
import gzip
import json
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent


def load(pp):
    b = pp.read_bytes()
    if pp.suffix == '.gz':
        b = gzip.decompress(b)
    return json.loads(b)


def harvest_forests(obj, edges, roots, ecpp):
    """Collect (child,parent) edges / roots / ecpp rows from any packet-shaped object."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == 'owners' and isinstance(v, list):
                for e in v:
                    if isinstance(e, (list, tuple)) and len(e) == 2 and isinstance(e[0], int) \
                            and isinstance(e[1], int) and e[0] > 2 and e[1] > 2:
                        edges.add((e[0], e[1]))
            elif k == 'edges' and isinstance(v, list):
                for e in v:
                    if isinstance(e, (list, tuple)) and len(e) == 2 and isinstance(e[0], int) \
                            and isinstance(e[1], int) and e[0] > 2 and e[1] > 2:
                        edges.add((e[0], e[1]))
            elif k == 'roots' and isinstance(v, list):
                for q in v:
                    if isinstance(q, int) and q > 2 and q % 2:
                        roots.add(q)
            elif k == 'ecpp' and isinstance(v, dict):
                for kk, vv in v.items():
                    ecpp.setdefault(str(kk), vv)
            else:
                harvest_forests(v, edges, roots, ecpp)
    elif isinstance(obj, list):
        for x in obj:
            harvest_forests(x, edges, roots, ecpp)


def main():
    edges, roots, ecpp = set(), set(), {}
    pats = [
        'FinalNight2400/LowSeven/Low18.json.gz',
        'FinalNight2400/LowSeven/Seven16.json.gz',
        'FinalNight2400/LowSeven/Seven48.json.gz',
        'NightSevenForest/Release/Forest*.json.gz',
        'NightSevenForest/Release/Ladder*.json.gz',
        'NightSevenForest/Release/Split*.json.gz',
        'UnifiedEvening2400/B/Slim/F*.json.gz',
    ]
    files = []
    for pat in pats:
        files += sorted(R.glob(pat))
    print('packet files', len(files), flush=True)
    for f in files:
        try:
            d = load(f)
        except Exception as ex:
            print('skip', f.name, type(ex).__name__, flush=True)
            continue
        before = len(edges)
        harvest_forests(d, edges, roots, ecpp)
        print('%-22s edges +%6d total %7d roots %6d ecpp %6d' % (
            f.name, len(edges) - before, len(edges), len(roots), len(ecpp)), flush=True)
    # adjacency
    adj = {}
    for q, z in edges:
        adj.setdefault(z, []).append(q)
    # drop self/cycles-of-2
    adj = {z: sorted(set(v) - {z}) for z, v in adj.items()}
    # strongly trim: keep parents that appear as children or roots? keep all for now
    out = {'edges': sorted(map(list, edges)), 'roots': sorted(roots),
           'ecpp_keys': len(ecpp), 'adj_parents': len(adj)}
    (HERE / 'adj718.json.gz').write_bytes(gzip.compress(
        json.dumps(adj, separators=(',', ':')).encode(), 6, mtime=0))
    (HERE / 'ecpp718.json.gz').write_bytes(gzip.compress(
        json.dumps(ecpp, separators=(',', ':')).encode(), 6, mtime=0))
    print('wrote adj718.json.gz parents', len(adj), 'edges', len(edges))
    print('declared root primes', len(roots))


if __name__ == '__main__':
    main()
