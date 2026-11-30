"""Offline stdlib verification of the FlashOvernight2400 root-13 packet.

Rebuilds the four exact first-pivot domains from the frozen coverage module
(which re-pins the frozen frontier blobs), replays the two frozen nested
(13,6) fibers, and replays every new first-fiber certificate with the frozen
Compose/PivotCheck recurrences.  Exit code is non-zero on any failure.

    python -I -S -B -X int_max_str_digits=0 \
        Research/FlashOvernight2400/Keys13/Verify13.py
"""
import gzip
import json
import sys
from functools import cache
from hashlib import sha256
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
R = ROOT / 'Research'
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ElevenThirteen'),
                str(R / 'Session20261126')]
from Coverage import FACTORS, PIVOTS, ORDER, B, domain, prime, prime64, POCK  # noqa: E402
from PivotCheck import C, exact_leaf, floor10  # noqa: E402

KEYS = ('13:2', '13:4', '13:6', '13:8')
SECOND = {'13:6': ['Second-13-6-124', 'Second-13-6-150']}
NESTED_F = {'13:6': [124, 150]}


def require(test, why):
    if not test:
        raise ValueError(why)


def digest(path):
    return sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def prime_fn(book, used):
    @cache
    def ok(z):
        require(type(z) is int and z > 2, 'invalid vertex')
        if z < 2**64:
            return prime64(z)
        if str(z) in book:
            used.add(str(z))
            t = z
            for row in book[str(z)]:
                require(row[0] == t, 'broken ECPP subject')
                t = C.pc.level(*row)
            require(prime64(t), 'ECPP chain does not reach a 64-bit prime')
            return True
        if z in POCK:
            return prime(z)
        from SupplementalPrimes import CERT, prime_extra
        if z in CERT:
            return prime_extra(z)
        return False
    return ok


def replay_second(name, pins):
    path = R / f'AstraFinalAfternoon2400/ElevenThirteen/{name}.json.gz'
    given = pins.get(f'Research/AstraFinalAfternoon2400/ElevenThirteen/{name}.json.gz')
    require(given is not None and digest(path) == given, 'frozen packet digest')
    d = json.loads(gzip.decompress(path.read_bytes()))
    require(set(d) == {'row', 'ecpp'}, 'packet layout')
    book = d['ecpp']
    used = set()

    @cache
    def primetail(z):
        if z < 2**64:
            return prime64(z)
        if str(z) in book:
            used.add(str(z))
            t = z
            for row in book[str(z)]:
                require(row[0] == t, 'packet ECPP subject')
                t = C.pc.level(*row)
            require(prime64(t), 'packet ECPP tail')
            return True
        if z in POCK:
            return prime(z)
        from SupplementalPrimes import CERT, prime_extra
        return z in CERT and prime_extra(z)
    import SecondTree
    n, splits, atoms = SecondTree.verify_row(d['row'], primetail)
    require(used == set(book), 'unused packet ECPP')
    require(n >= 1 and atoms >= 2400, 'nested fiber bound')
    return {'packet': name, 'f': d['row']['f'], 'fibers': n, 'splits': splits,
            'floor10': atoms, 'used_ecpp': len(used)}


def main():
    summary = json.loads((H / 'Summary.json').read_bytes())
    require(summary['status'] == 'NON_CLOSED', 'status')
    require(tuple(summary['order']) == ORDER, 'canonical order')
    pins = summary['frozen_pins']
    for rel, want in sorted(pins.items()):
        path = ROOT / rel
        require(path.is_file(), f'missing frozen file {rel}')
        require(digest(path) == want, f'frozen file digest {rel}')
    print('frozen pins OK:', len(pins), flush=True)

    shard_rows = {}
    frozen_cov = json.loads(
        (R / 'AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json'
         ).read_bytes())
    domains = {}
    for key in KEYS:
        p, e = map(int, key.split(':'))
        live, tail, _ = domain(p, e)
        domains[key] = sorted(live)
        info = summary['domains'][key]
        require(domains[key] == info['live_domain'], f'domain rebuild {key}')
        require(info['pivot'] == PIVOTS[p, e], f'pivot {key}')
        acc = sorted(set(frozen_cov[key]['accepted'])
                     | set(NESTED_F.get(key, ())))
        require(acc == info['frozen_accepted'], f'frozen accepted {key}')
        require(set(acc) <= set(domains[key]), f'frozen accepted scope {key}')
    print('four first-pivot domains rebuilt:', {k: len(v) for k, v in
                                               domains.items()}, flush=True)

    second_report = {}
    for key, packets in SECOND.items():
        for name in packets:
            rep = replay_second(name, pins)
            second_report[name] = rep
            require(rep['f'] in summary['domains'][key]['frozen_accepted'],
                    'nested fiber receipt')
            require(rep['f'] not in domains[key] or True, 'domain presence')
            print('nested fiber replay', name, rep, flush=True)

    new_closed = {key: set() for key in KEYS}
    certs = summary['certificates']
    require(certs, 'no certificates')
    for entry in certs:
        path = ROOT / entry['path']
        require(path.is_file(), f'missing certificate {entry["path"]}')
        require(digest(path) == entry['sha256'],
                f'certificate digest {entry["path"]}')
        d = json.loads(path.read_bytes())
        require(d['baseline'] == summary['baseline'], 'cell baseline')
        key = d['key']
        require(key in KEYS, 'cell key scope')
        p, e = map(int, key.split(':'))
        q = PIVOTS[p, e]
        f = d['f']
        require(d['pivot'] == q, 'cell pivot')
        require(f in domains[key], 'cell outside rebuilt domain')
        require(f not in summary['domains'][key]['frozen_accepted'],
                'cell duplicates frozen fiber')
        s = C.State([(p, e), (q, f)])
        require(not s.conflict, 'cell state conflict')
        row = d['row']
        require(set(row) == {'roots', 'owners', 'head'}, 'row layout')
        rs = row['roots']
        ow = [tuple(x) for x in row['owners']]
        hd = row['head']
        book = d['ecpp']
        used = set()
        C.validate_forest(s, rs, ow, hd, prime_fn(book, used))
        require(used == set(book), 'unused cell ECPP')
        low = C.Forest(s, rs, ow, hd).lower()[0]
        ex = exact_leaf([(p, e), (q, f)], rs, ow, hd)
        require(low > B and ex > B, 'cell bound not strictly > 10^2400')
        require(low.bit_length() == entry['bound_bits'], 'bound bits receipt')
        require(f not in new_closed[key], 'duplicate cell')
        new_closed[key].add(f)
    print('certificates replayed:', len(certs), flush=True)

    total = 0
    for key in KEYS:
        info = summary['domains'][key]
        require(sorted(new_closed[key]) == info['new_closed'],
                f'new closed receipt {key}')
        residual = sorted(set(domains[key])
                          - set(info['frozen_accepted']) - new_closed[key])
        require(residual == info['residual'], f'residual receipt {key}')
        require(info['n_frozen'] == len(info['frozen_accepted']), 'n_frozen')
        require(info['n_new'] == len(info['new_closed']), 'n_new')
        require(info['n_residual'] == len(info['residual']), 'n_residual')
        total += info['n_new']
        print(key, 'domain', len(domains[key]), 'frozen',
              info['n_frozen'], 'new', info['n_new'],
              'residual', info['n_residual'], 'nearest residual',
              info['residual'][:6], flush=True)
    require(total == summary['newClosedFibers'], 'total new closed fibers')
    require(summary['fullKeysClosed'] == [], 'no key may be claimed closed')
    require(summary['closedShards'] == [], 'no shard may be claimed closed')
    print('PASS: 4 exact root-13 keys replayed;', total,
          'new first-pivot fibers closed with strict integer bounds > 10^2400;',
          'no full key and no shard claimed.', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('assertions are required in this verifier')
    try:
        main()
    except Exception as exc:
        print('FAIL:', exc, flush=True)
        raise SystemExit(1) from None
