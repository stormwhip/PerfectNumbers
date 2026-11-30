"""Independently update OpenFrontier.json from the frozen PR #22 baseline by removing
the newly proved full key (11,48) from both KeyToShards and ShardRemainders, verifying exact
bidirectional mapping consistency and recomputing all counts.

Usage:
  python -I -S -B UpdateLedger.py          # write Research/ClaudeOpus2400/OpenFrontier.json
  python -I -S -B UpdateLedger.py --check  # verify existing file matches recomputation
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN_OF = ROOT / 'Research' / 'FlashOvernight2400' / 'OpenFrontier.json'
OUT_OF = HERE / 'OpenFrontier.json'
BASELINE_SHA = 'de6657884532c77cde119251c34ca29d59b497d6'


def build_ledger():
    old = json.loads(FROZEN_OF.read_bytes())
    assert old['ClosedShards'] == 3037 and old['OpenShards'] == 35
    assert old['DistinctKeys'] == 43 and old['SingletonShards'] == 28

    rem = {s: [list(k) for k in ks] for s, ks in old['ShardRemainders'].items()}
    k2s = {k: list(v) for k, v in old['KeyToShards'].items()}

    # Remove PROVED_FULL_KEY (11,48) from both directions
    assert '11,48' in k2s and k2s['11,48'] == ['P11_I00002']
    del k2s['11,48']
    assert [11, 48] in rem['P11_I00002']
    rem['P11_I00002'] = [k for k in rem['P11_I00002'] if k != [11, 48]]

    # Check if any shard became empty
    newly_closed = sorted(s for s, ks in rem.items() if not ks)
    for s in newly_closed:
        del rem[s]

    # Independently rebuild KeyToShards from ShardRemainders and assert exact equality
    rebuilt = defaultdict(list)
    for s, ks in sorted(rem.items()):
        for p, e in ks:
            rebuilt[f'{p},{e}'].append(s)
    rebuilt = {k: sorted(v) for k, v in sorted(rebuilt.items())}
    assert rebuilt == {k: sorted(v) for k, v in sorted(k2s.items())}, 'bidirectional mismatch'

    # Recompute ByRoot from old['ByRoot']
    by_root = json.loads(json.dumps(old['ByRoot']))
    # Update root 11 counts
    by_root['11']['Keys'] = sorted(int(k.split(',')[1]) for k in rebuilt if k.startswith('11,'))
    by_root['11']['Open'] = sum(1 for s in rem if s.startswith('P11_'))
    by_root['11']['Closed'] = 341 - by_root['11']['Open']

    edges = sum(len(ks) for ks in rem.values())
    singletons = sum(1 for ks in rem.values() if len(ks) == 1)
    assert len(rem) == 35 and len(rebuilt) == 42 and singletons == 29 and edges == 45
    assert newly_closed == []

    new = dict(
        BaselineCommit=BASELINE_SHA,
        LedgerBaseCommit=old['BaselineCommit'],
        GlobalStatus='INCOMPLETE_FRONTIER',
        TotalShards=3072,
        ClosedShards=3072 - len(rem),
        OpenShards=len(rem),
        DistinctKeys=len(rebuilt),
        SingletonShards=singletons,
        ShardKeyEdges=edges,
        NewFullKeys=[[11, 48]],
        NewClosedShards=newly_closed,
        KeyToShards=rebuilt,
        ShardRemainders={s: rem[s] for s in sorted(rem)},
        ByRoot=by_root,
        Links=dict(
            Proof='Research/ClaudeOpus2400/Proof.md',
            Results='Research/ClaudeOpus2400/Results.json',
            Verify='Research/ClaudeOpus2400/Verify.py',
        ),
    )
    return new


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    new = build_ledger()
    if '--check' in sys.argv:
        cur = json.loads(OUT_OF.read_bytes())
        assert cur == new, 'OpenFrontier.json mismatch'
        print('PASS  OpenFrontier.json matches independent recomputation (3037/3072 closed, 35 open, 42 keys, 29 singletons, 45 edges)', flush=True)
    else:
        OUT_OF.write_text(json.dumps(new, indent=2) + '\n', encoding='utf8')
        print('WROTE OpenFrontier.json (3037/3072 closed, 35 open, 42 keys, 29 singletons, 45 edges)', flush=True)
