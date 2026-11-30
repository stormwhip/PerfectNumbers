"""Build per-cell certificates and the merged residual/summary for root 13.

Reads discovery result JSONs (from Grow13.py --mode lift) and independently
re-verifies every claimed closed cell with the frozen recurrences before
writing certs/cell_<key>_<f>.json, Residual13.json and Summary.json.
"""
import argparse
import gzip
import json
import sys
from hashlib import sha256
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
R = ROOT / 'Research'
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ElevenThirteen'),
                str(R / 'Session20261126')]
from Coverage import FACTORS, PIVOTS, ORDER, B, domain, prime64, prime, POCK  # noqa: E402
from PivotCheck import C, exact_leaf, floor10  # noqa: E402

FROZEN = {
    'Research/Nov25/Compose/Compose.py':
        R / 'Nov25/Compose/Compose.py',
    'Research/NightLowRoute/Release/ForestReplay.py':
        R / 'NightLowRoute/Release/ForestReplay.py',
    'Research/NightSevenForest/Release/PrimeCheck.py':
        R / 'NightSevenForest/Release/PrimeCheck.py',
    'Research/Session20261126/PivotCheck.py':
        R / 'Session20261126/PivotCheck.py',
    'Research/AstraFinalAfternoon2400/ElevenThirteen/Coverage.py':
        R / 'AstraFinalAfternoon2400/ElevenThirteen/Coverage.py',
    'Research/AstraFinalAfternoon2400/ElevenThirteen/SupplementalPrimes.py':
        R / 'AstraFinalAfternoon2400/ElevenThirteen/SupplementalPrimes.py',
    'Research/AstraFinalAfternoon2400/ElevenThirteen/SecondTree.py':
        R / 'AstraFinalAfternoon2400/ElevenThirteen/SecondTree.py',
    'Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json':
        R / 'AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json',
    'Research/AstraFinalAfternoon2400/ElevenThirteen/Second-13-6-124.json.gz':
        R / 'AstraFinalAfternoon2400/ElevenThirteen/Second-13-6-124.json.gz',
    'Research/AstraFinalAfternoon2400/ElevenThirteen/Second-13-6-150.json.gz':
        R / 'AstraFinalAfternoon2400/ElevenThirteen/Second-13-6-150.json.gz',
}
SECOND = {'13:6': [124, 150]}
KEYS = ('13:2', '13:4', '13:6', '13:8')
SHARDS = {'P13_I00001': ['13:2', '13:8'], 'P13_I00002': ['13:4'],
          'P13_I00003': ['13:6'], 'P13_I00111': ['13:612'],
          'P13_I00113': ['13:618']}


def digest(path):
    return sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def prime_fn(book, used):
    from functools import cache

    @cache
    def ok(z):
        if z < 2**64:
            return prime64(z)
        if str(z) in book:
            used.add(str(z))
            t = z
            for row in book[str(z)]:
                if row[0] != t:
                    return False
                t = C.pc.level(*row)
            return prime64(t)
        if z in POCK:
            return prime(z)
        try:
            from SupplementalPrimes import CERT, prime_extra
            if z in CERT:
                return prime_extra(z)
        except Exception:
            pass
        return False
    return ok


def verify_cell(d):
    key = d['key']
    p, e = map(int, key.split(':'))
    q = PIVOTS[p, e]
    f = d['f']
    s = C.State([(p, e), (q, f)])
    row = d['row']
    rs, ow, hd = row['roots'], [tuple(x) for x in row['owners']], row['head']
    book = d.get('ecpp', {})
    used = set()
    C.validate_forest(s, rs, ow, hd, prime_fn(book, used))
    low = min(C.Forest(s, rs, ow, hd).lower()[0],
              exact_leaf([(p, e), (q, f)], rs, ow, hd))
    if not low > B:
        raise ValueError(f'cell not closed {key} f={f}')
    if used != set(book):
        raise ValueError(f'unused ecpp {key} f={f}')
    return {'bound_bits': low.bit_length(), 'floor10': floor10(low),
            'row_sha256': sha256(json.dumps(row, separators=(',', ':'),
                                           sort_keys=True).encode()).hexdigest(),
            'n_roots': len(rs), 'n_owners': len(ow)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', nargs='+', default=[])
    ap.add_argument('--baseline', default='4793cb5a3b215cb25e11f051a7e8c4a1281b7575')
    a = ap.parse_args()
    recon = json.loads((H / 'Residual13.json').read_bytes())
    cov = json.loads(FROZEN[
        'Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json'
    ].read_bytes())
    domains = {}
    frozen_acc = {}
    for key in KEYS:
        p, e = map(int, key.split(':'))
        live, tail, _ = domain(p, e)
        domains[key] = live
        acc = set(cov[key]['accepted'])
        acc.update(SECOND.get(key, ()))
        if not acc <= set(live):
            raise ValueError(f'frozen accepted outside domain {key}')
        frozen_acc[key] = sorted(acc)
    new_closed = {key: set() for key in KEYS}
    cells = {}
    for rf in a.results:
        res = json.loads((H / rf).read_bytes())
        for fs, rec in res.items():
            if not rec.get('closed'):
                continue
            key = rec['key']
            f = int(rec['f'])
            if f not in domains[key]:
                raise ValueError(f'outside domain {key} {f}')
            if f in frozen_acc[key]:
                print('skip already frozen', key, f)
                continue
            info = verify_cell(rec)
            rec['verify'] = info
            cells[f'{key}_{f}'] = rec
            new_closed[key].add(f)
            print('CERTIFIED', key, f, info['bound_bits'], 'bits', flush=True)
    # frozen second packets replay (independent of discovery)
    second_ok = {}
    second_ok['Second-13-6-124'] = verify_second('Second-13-6-124')
    second_ok['Second-13-6-150'] = verify_second('Second-13-6-150')
    out = {key: {'pivot': PIVOTS[tuple(map(int, key.split(':')))],
                 'domain_size': len(domains[key]),
                 'live_domain': domains[key],
                 'frozen_accepted': frozen_acc[key],
                 'new_closed': sorted(new_closed[key]),
                 'residual': sorted(set(domains[key]) - set(frozen_acc[key])
                                    - new_closed[key])} for key in KEYS}
    for key in KEYS:
        out[key]['n_frozen'] = len(frozen_acc[key])
        out[key]['n_new'] = len(new_closed[key])
        out[key]['n_residual'] = len(out[key]['residual'])
    total_new = sum(v['n_new'] for v in out.values())
    certs = []
    (H / 'certs').mkdir(exist_ok=True)
    for name, rec in sorted(cells.items()):
        payload = {'key': rec['key'], 'f': rec['f'],
                   'pivot': PIVOTS[tuple(map(int, rec['key'].split(':')))],
                   'row': rec['row'], 'ecpp': rec.get('ecpp', {}),
                   'verify': rec['verify'], 'method': 'lift-witness-forest',
                   'baseline': a.baseline}
        safe = name.replace(':', '_')
        path = H / 'certs' / f'cell_{safe}.json'
        path.write_bytes(json.dumps(payload, sort_keys=True).encode())
        certs.append({'path': str(path.relative_to(ROOT)).replace('\\', '/'),
                      'sha256': digest(path), 'key': rec['key'],
                      'f': rec['f'], 'bound_bits': rec['verify']['bound_bits']})
    summary = {
        'name': 'FlashOvernight2400/Keys13',
        'status': 'NON_CLOSED',
        'baseline': a.baseline,
        'branch': 'research/flash-overnight-2400',
        'order': list(ORDER),
        'target': 'exact keys (13,2),(13,4),(13,6),(13,8) first-pivot fibers',
        'domains': out,
        'shards': SHARDS,
        'newClosedFibers': total_new,
        'fullKeysClosed': [],
        'closedShards': [],
        'frozen_replays': second_ok,
        'certificates': certs,
        'frozen_pins': {k: digest(v) for k, v in FROZEN.items()},
        'verifier': 'Verify13.py',
        'verify_cmd': ('python -I -S -B -X int_max_str_digits=0 '
                       'Research/FlashOvernight2400/Keys13/Verify13.py'),
        'notes': ('Conditional first-pivot fibers only; shard credit requires '
                  'all domain fibers closed. Counts per key never added across '
                  'keys or layers.'),
    }
    (H / 'Summary.json').write_bytes(
        json.dumps(summary, indent=1, sort_keys=True).encode())
    print('new closed fibers', total_new,
          {k: v['n_new'] for k, v in out.items()},
          'residual', {k: v['n_residual'] for k, v in out.items()}, flush=True)


def verify_second(name):
    """Replay a frozen second-fiber packet with frozen SecondTree.verify_row."""
    path = R / f'AstraFinalAfternoon2400/ElevenThirteen/{name}.json.gz'
    d = json.loads(gzip.decompress(path.read_bytes()))
    book = d['ecpp']
    used = set()
    from functools import cache

    @cache
    def primetail(z):
        if z < 2**64:
            return prime64(z)
        if str(z) not in book:
            if z in POCK:
                return prime(z)
            from SupplementalPrimes import CERT, prime_extra
            return z in CERT and prime_extra(z)
        t = z
        for row in book[str(z)]:
            if row[0] != t:
                return False
            t = C.pc.level(*row)
        return prime64(t)
    import SecondTree
    n, splits, atoms = SecondTree.verify_row(d['row'], primetail)
    return {'packet': name, 'fibers': n, 'splits': splits,
            'min_atom_floor': atoms, 'used_ecpp': len(used)}


if __name__ == '__main__':
    main()
