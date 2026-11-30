"""V independent re-derivation of the frozen 3072-shard / 43-key ledger.

Reads ONLY two frozen inputs:
  Research/FermatRootValuation/Results.csv                 (census: shard,p,d,mode,...)
  Research/DualKeyBreakthrough2400/OpenFrontier.json        (frozen ledger)
and rebuilds the complete shard-key relation from scratch.  Does not import
Research/FlashOvernight2400/Ledger.py or any other project module.

Checks (all must pass; exit non-zero on first failure):
  * census: 3072 distinct shards, columns well formed, shard name encodes root,
    per-root shard counts, mode/result values, d ranges.
  * frontier: KeyToShards and ShardRemainders are exact inverses (both directions,
    including multiplicities); every edge (shard,(p,e)) has p == census root(p);
    e == d or (census mode == 'divisor' and (d+1) | (e+1)); exact-mode shards
    carry no remainder keys.
  * counts recomputed independently: closed=3072-#open, open, keys, singleton,
    links; ByRoot per-root {Closed,Open,Keys}; GlobalStatus; NewFullKeys.
  * census result-column cross-check: every open shard must be census result OPEN
    (informational print of any shard whose result differs).

Usage: python -I -S -B -X int_max_str_digits=0 VerifyBaseline.py
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CENSUS = ROOT / 'Research' / 'FermatRootValuation' / 'Results.csv'
LEDGER = ROOT / 'Research' / 'DualKeyBreakthrough2400' / 'OpenFrontier.json'
TOTAL = 3072
ROOTS = ('3', '5', '7', '11', '13', '17', '19', '31')
MODES = {'divisor', 'exact'}

FAIL = []


def check(cond, msg):
    if cond:
        print('PASS ' + msg)
    else:
        print('FAIL ' + msg)
        FAIL.append(msg)


def main():
    assert __debug__, 'run without -O'
    # ---------------- census ----------------
    raw = CENSUS.read_text(encoding='utf-8-sig')
    rows = list(csv.DictReader(raw.splitlines()))
    check(len(rows) == TOTAL, 'census rows == %d (got %d)' % (TOTAL, len(rows)))
    shard, root, dval, mode, result = {}, {}, {}, {}, {}
    for r in rows:
        s = r['shard']
        if s in shard:
            FAIL.append('duplicate shard %s' % s)
        shard[s] = True
        p = int(r['p'])
        d = int(r['d'])
        root[s] = p
        dval[s] = d
        mode[s] = r['mode']
        result[s] = r['result']
    check(len(shard) == TOTAL, 'census shards distinct == %d' % len(shard))
    bad_name = [s for s in shard if not s.startswith('P%d_I' % root[s])]
    check(not bad_name, 'shard name prefix encodes root (bad=%r)' % bad_name[:5])
    check(all(str(root[s]) in ROOTS for s in shard), 'roots in canonical set')
    check(all(mode[s] in MODES for s in shard), 'modes in %r' % (MODES,))
    check(all(dval[s] >= 1 for s in shard), 'd >= 1 for all shards')
    per_root = defaultdict(int)
    for s in shard:
        per_root[str(root[s])] += 1
    exp_root = {'3': 676, '5': 481, '7': 412, '11': 341, '13': 325, '17': 297,
                '19': 287, '31': 253}
    check(dict(per_root) == exp_root, 'census per-root shard counts == receipt %r' % exp_root)

    # ---------------- frontier ----------------
    led = json.loads(LEDGER.read_bytes())
    rem = led['ShardRemainders']
    k2s = led['KeyToShards']
    check(led['TotalShards'] == TOTAL, 'ledger TotalShards == %d' % TOTAL)
    check(set(rem) <= set(shard), 'every open shard exists in census')
    # exact inverse: ShardRemainders -> KeyToShards
    inv = defaultdict(list)
    edges = 0
    for s in sorted(rem):
        ks = rem[s]
        check(len(ks) == len({tuple(k) for k in ks}), 'no duplicate key on shard %s' % s)
        for k in ks:
            q, e = int(k[0]), int(k[1])
            edges += 1
            check(q == root[s], 'edge (%s,%d) root matches census root %d of %s' % (q, e, root[s], s))
            ok = (e == dval[s]) or (mode[s] == 'divisor' and (e + 1) % (dval[s] + 1) == 0)
            check(ok, 'edge (%s,%d) exponent compatible with (d=%d,mode=%s) on %s'
                  % (q, e, dval[s], mode[s], s))
            inv['%d,%d' % (q, e)].append(s)
    rebuilt_k2s = {k: sorted(v) for k, v in inv.items()}
    check(rebuilt_k2s == {k: list(v) for k, v in k2s.items()},
          'independent inverse(ShardRemainders) == frozen KeyToShards')
    # reverse direction: every shard listed by KeyToShards is in ShardRemainders with the key
    back = defaultdict(list)
    for k, ss in k2s.items():
        for s in ss:
            back[s].append(tuple(map(int, k.split(','))))
    rebuilt_rem = {s: [list(t) for t in sorted(back[s])] for s in k2s_sorted(back) if back[s]}
    check({s: [list(t) for t in rem[s]] for s in rem} == rebuilt_rem,
          'independent inverse(KeyToShards) == frozen ShardRemainders')
    # exact-mode shards carry no remainder keys
    ex_with_keys = [s for s in rem if mode[s] == 'exact']
    check(not ex_with_keys, 'no remainder keys on exact-mode shards (bad=%r)' % ex_with_keys[:5])

    # ---------------- counts ----------------
    n_open = len(rem)
    n_keys = len(k2s)
    n_links = sum(len(v) for v in rem.values())
    n_single = sum(1 for v in rem.values() if len(v) == 1)
    n_closed = TOTAL - n_open
    check(n_open == 35, 'open shards == 35 (got %d)' % n_open)
    check(n_closed == 3037, 'closed shards == 3037 (got %d)' % n_closed)
    check(n_keys == 43, 'distinct keys == 43 (got %d)' % n_keys)
    check(n_single == 28, 'singleton shards == 28 (got %d)' % n_single)
    check(n_links == 46, 'shard-key links == 46 (got %d)' % n_links)
    check(led['ClosedShards'] == n_closed and led['OpenShards'] == n_open
          and led['DistinctKeys'] == n_keys and led['SingletonShards'] == n_single
          and led['Links'] == n_links, 'frozen count fields agree with recomputation')
    check(led['GlobalStatus'] == 'INCOMPLETE_FRONTIER' and n_open > 0,
          'GlobalStatus INCOMPLETE_FRONTIER consistent with nonempty frontier')
    check([list(k) for k in led['NewFullKeys']] == [[7, 34]], 'NewFullKeys == [[7,34]]')

    # ---------------- ByRoot ----------------
    open_by_root = defaultdict(int)
    keys_by_root = defaultdict(set)
    for s in rem:
        open_by_root[root[s]] += 1
        for k in rem[s]:
            keys_by_root[root[s]].add(int(k[1]))
    byroot = {}
    for r in ROOTS:
        q = int(r)
        byroot[r] = dict(Closed=per_root[r] - open_by_root[q], Open=open_by_root[q],
                         Keys=sorted(keys_by_root[q]))
    check(byroot == led['ByRoot'], 'recomputed ByRoot == frozen ByRoot')
    if byroot != led['ByRoot']:
        for r in ROOTS:
            if byroot[r] != led['ByRoot'].get(r):
                print('  ByRoot mismatch root %s: recomputed %r frozen %r'
                      % (r, byroot[r], led['ByRoot'].get(r)))

    # ---------------- census result cross-check (informational + one hard check) ----
    non_open = [(s, result[s]) for s in rem if result[s] != 'OPEN']
    check(not non_open,
          'every open shard has census result OPEN (differing=%r)' % non_open[:10])

    # ---------------- overall ----------------
    print('\nBASELINE RECONSTRUCTION: %d shards, %d closed, %d open, %d keys, %d links, %d singletons'
          % (TOTAL, n_closed, n_open, n_keys, n_links, n_single))
    if FAIL:
        print('RESULT: FAIL (%d failed checks); first failure: %s' % (len(FAIL), FAIL[0]))
        return 1
    print('RESULT: PASS (all independent baseline checks)')
    return 0


def k2s_sorted(d):
    return sorted(d)


if __name__ == '__main__':
    raise SystemExit(main())
