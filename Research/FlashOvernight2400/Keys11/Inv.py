"""Inventory current exact coverage for root-11 keys: domains, forest/second/price packets.

Read-only over frozen dirs. Prints compact per-key summaries.
"""
import gzip, json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R/'Research/AstraFinalAfternoon2400/ElevenThirteen'),
                str(R/'Research/Session20261126'), str(R/'Research/Nov25/Compose')]
from Coverage import FACTORS, PIVOTS, ORDER, B, domain, prime, prime64
from PivotCheck import C, exact_leaf, floor10

E = R/'Research/AstraFinalAfternoon2400/ElevenThirteen'
KEYS = [(11,4),(11,6),(11,16),(11,18),(11,48)]


def load_gz(p):
    return json.loads(gzip.decompress(Path(p).read_bytes()))


def main():
    packs = load_gz(E/'Forests.json.gz')
    print('forest keys', sorted(packs['rows']), 'ecpp', len(packs['ecpp']))
    for key, item in sorted(packs['rows'].items()):
        p, e = map(int, key.split(':'))
        info = []
        for sf, leaf in sorted(item.items(), key=lambda x: int(x[0])):
            info.append((int(sf), len(leaf['roots']), len(leaf['owners']), leaf['head']))
        print(key, 'n=', len(info), info[:6], '...' if len(info) > 6 else '')
    print()
    for k in KEYS:
        p, e = k
        live, tail, rej = domain(p, e)
        print('KEY', k, 'pivot', PIVOTS[k], 'live', len(live), 'tail', tail, 'rej', len(rej))
        print('  live head', live[:10], 'live tail', live[-6:])
    print()
    seconds = []
    for fpath in sorted(E.glob('Second-*.json.gz')):
        d = load_gz(fpath)
        row = d['row']
        seconds.append((row['p'], row['e'], row['f'], fpath.name, len(d['ecpp'])))
    for s in seconds:
        print('SECOND', s)
    print()
    # price48
    for name in ('Price48Depth.json.gz',):
        d = load_gz(E/name)
        print('PRICE48 keys', list(d.keys())[:10], 'len', len(d) if isinstance(d, dict) else None)


if __name__ == '__main__':
    main()
