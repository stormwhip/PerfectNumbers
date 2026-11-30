"""FlashOvernight2400 ledger: start from the frozen current ledger, remove newly proved full keys,
recompute shard/key counts and per-root coverage exactly. No summing across keys.

Usage:
  python -I -S -B Ledger.py                       # reproduce frozen ledger (delta must be empty)
  python -I -S -B Ledger.py --keys 7,12 --check   # apply new full keys and sanity-check output
  python -I -S -B Ledger.py --keys 7,12 --write   # write OpenFrontier.json
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent / 'DualKeyBreakthrough2400' / 'OpenFrontier.json'
CENSUS = ROOT / 'Research' / 'FermatRootValuation' / 'Results.csv'
FROZEN_COMMIT = '4793cb5a3b215cb25e11f051a7e8c4a1281b7575'
LEDGER_COMMIT = '32fec6a0cdc70ac96ed735ed4d9f33f792b2554b'


def load():
    base = json.loads(BASE.read_bytes())
    rows = list(csv.DictReader(CENSUS.read_text(encoding='utf-8-sig').splitlines()))
    assert len(rows) == 3072, len(rows)
    owner = {r['shard']: int(r['p']) for r in rows}
    d = int(rows[0]['d'])
    shardmode = {r['shard']: (int(r['p']), int(r['d']), r['mode']) for r in rows}
    assert len(set(owner)) == 3072
    return base, owner, shardmode


def apply(full):
    base, owner, shardmode = load()
    old_shard = base['ShardRemainders']
    old_key = base['KeyToShards']
    # consistency of frozen input: KeyToShards <-> ShardRemainders are exact inverses
    inv = defaultdict(list)
    for s, ks in old_shard.items():
        assert len(ks) == len({tuple(k) for k in ks})
        for k in ks:
            inv[f'{k[0]},{k[1]}'].append(s)
    assert dict(inv) == old_key, 'frozen KeyToShards is not the exact inverse of ShardRemainders'
    for s, ks in old_shard.items():
        p, d, mode = shardmode[s]
        for k in ks:
            q, e = k
            assert q == p, (s, k)
            assert e == d or (mode == 'divisor' and (e + 1) % (d + 1) == 0), (s, k, shardmode[s])
    full = {tuple(k) for k in full}
    known = {tuple(map(int, k.split(','))) for k in old_key}
    assert full <= known, ('unknown key', full - known)
    by_key, by_shard = defaultdict(list), defaultdict(list)
    for s in sorted(old_shard):
        for k in old_shard[s]:
            if tuple(k) in full:
                continue
            by_key[f'{k[0]},{k[1]}'].append(s)
            by_shard[s].append(k)
    new_closed = sorted(set(old_shard) - set(by_shard))
    counts = dict(closed=3072 - len(by_shard), open=len(by_shard), keys=len(by_key),
                  singleton=sum(1 for v in by_shard.values() if len(v) == 1),
                  links=sum(len(v) for v in by_shard.values()))
    byroot = {}
    for q, n in sorted(defaultdict(int, {p: list(owner.values()).count(p) for p in set(owner.values())}).items()):
        open_shards = [s for s in by_shard if owner[s] == q]
        keys = sorted({e for s in open_shards for p, e in by_shard[s] if p == q})
        byroot[str(q)] = dict(Closed=n - len(open_shards), Open=len(open_shards), Keys=keys)
    out = dict(BaselineCommit=FROZEN_COMMIT, LedgerBaseCommit=LEDGER_COMMIT,
               GlobalStatus='INCOMPLETE_FRONTIER' if by_shard else 'COMPLETE_FRONTIER',
               TotalShards=3072, ClosedShards=counts['closed'], OpenShards=counts['open'],
               DistinctKeys=counts['keys'], SingletonShards=counts['singleton'],
               NewFullKeys=[list(k) for k in sorted(full)], NewClosedShards=new_closed,
               KeyToShards=dict(sorted(by_key.items())), ShardRemainders=dict(sorted(by_shard.items())),
               ByRoot=byroot, Links=counts['links'])
    return out


if __name__ == '__main__':
    assert __debug__
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    keys = []
    for a in args:
        if ',' in a:
            keys.append(tuple(map(int, a.split(','))))
    base = json.loads(BASE.read_bytes())
    out = apply(keys)
    if not keys:
        # no-op must reproduce frozen ledger exactly (field by field, allowing new bookkeeping fields)
        for f in ('TotalShards', 'ClosedShards', 'OpenShards', 'DistinctKeys', 'SingletonShards',
                  'KeyToShards', 'ShardRemainders', 'ByRoot', 'Links', 'GlobalStatus'):
            assert out[f] == base[f], ('reproduction mismatch', f)
        assert out['NewClosedShards'] == []
        print('REPRODUCE OK', out['ClosedShards'], '/', out['TotalShards'], 'open', out['OpenShards'],
              'keys', out['DistinctKeys'], 'singleton', out['SingletonShards'], 'links', out['Links'])
        if '--write' in sys.argv:
            p = HERE / 'OpenFrontier.json'
            p.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf8')
            assert json.loads(p.read_text(encoding='utf8')) == out
            print('wrote', p)
    else:
        print('new full keys', sorted(keys))
        print('counts', out['ClosedShards'], '/', out['TotalShards'], 'open', out['OpenShards'],
              'keys', out['DistinctKeys'], 'singleton', out['SingletonShards'], 'links', out['Links'])
        print('new closed shards', out['NewClosedShards'])
        if '--write' in sys.argv:
            p = HERE / 'OpenFrontier.json'
            p.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf8')
            assert json.loads(p.read_text(encoding='utf8')) == out
            print('wrote', p)

    if '--check' in sys.argv:
        published = json.loads((HERE / 'OpenFrontier.json').read_bytes())
        assert published == out, 'published OpenFrontier.json differs from the reconstructed ledger'
        print('PASS published frontier matches the reconstruction')
