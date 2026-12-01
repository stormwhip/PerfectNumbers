"""Verify and build Research/GeminiMorning2400/OpenFrontier.json with exact bidirectional consistency.

Explicitly distinguishes:
  - Formally-accepted main ledger baseline prior to PR #23 final sign-off (43 distinct keys, 28 singletons)
  - PR #23 merged & CI-replayed frontier (42 distinct keys, 29 singletons, 35 open shards, 3037/3072 closed;
    GitHub Actions run 46538774233 passed 5/5 replay jobs including (11,48)).
  - GeminiMorning2400 delta: 0 new full keys, 0 new closed shards (all key-level breakthroughs are
    strictly classified as VERIFIED_CONDITIONAL; general theorems as PROVED_GENERAL_LEMMA).

Usage:
  python -I -S -B Research/GeminiMorning2400/LedgerCheck.py          # write OpenFrontier.json
  python -I -S -B Research/GeminiMorning2400/LedgerCheck.py --check  # verify existing file
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PR23_OF = ROOT / 'Research' / 'ClaudeOpus2400' / 'OpenFrontier.json'
OUT_OF = HERE / 'OpenFrontier.json'
BASELINE_SHA = '2a10c059d60077117179e37ff3af6bb1f29d7b68'
PR23_MERGE_SHA = '78de878afb0e662e209ad4ee141e65278a42f50e'


def build_ledger():
    base = json.loads(PR23_OF.read_bytes())
    assert base['TotalShards'] == 3072 and base['ClosedShards'] == 3037
    assert base['OpenShards'] == 35 and base['DistinctKeys'] == 42
    assert base['SingletonShards'] == 29 and base['ShardKeyEdges'] == 45

    rem = {s: [list(k) for k in ks] for s, ks in sorted(base['ShardRemainders'].items())}
    k2s = {k: sorted(v) for k, v in sorted(base['KeyToShards'].items())}

    # Bidirectional consistency verification
    rebuilt = defaultdict(list)
    for s, ks in rem.items():
        for p, e in ks:
            rebuilt[f'{p},{e}'].append(s)
    rebuilt = {k: sorted(v) for k, v in sorted(rebuilt.items())}
    assert rebuilt == k2s, 'KeyToShards != inverse(ShardRemainders)'

    singletons = sum(1 for ks in rem.values() if len(ks) == 1)
    edges = sum(len(ks) for ks in rem.values())
    assert singletons == 29 and edges == 45 and len(rem) == 35 and len(rebuilt) == 42

    return dict(
        BaselineCommit=BASELINE_SHA,
        PR23MergeCommit=PR23_MERGE_SHA,
        PR23ReplayCIRun='46538774233',
        GlobalStatus='INCOMPLETE_FRONTIER',
        FormalMainBaselineNote='Main formal ledger records 43 keys prior to final PR #23 audit sign-off; PR #23 merged and passed 5/5 independent CI replay (42 keys, (11,48) replayed).',
        TotalShards=3072,
        ClosedShards=3037,
        OpenShards=35,
        DistinctKeys=42,
        SingletonShards=29,
        ShardKeyEdges=45,
        NewFullKeys=[],
        NewClosedShards=[],
        KeyToShards=rebuilt,
        ShardRemainders=rem,
        ByRoot=base['ByRoot'],
        Links=dict(
            Proof='Research/GeminiMorning2400/Proof.md',
            Results='Research/GeminiMorning2400/Results.json',
            Verify='Research/GeminiMorning2400/Verify.py',
        ),
    )


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    new = build_ledger()
    if '--check' in sys.argv:
        cur = json.loads(OUT_OF.read_bytes())
        assert cur == new, 'OpenFrontier.json mismatch'
        print('PASS  OpenFrontier.json matches exact bidirectional check (3037/3072 closed, 35 open, 42 keys, 29 singletons, 45 edges)', flush=True)
    else:
        OUT_OF.write_text(json.dumps(new, indent=2) + '\n', encoding='utf8')
        print('WROTE OpenFrontier.json (3037/3072 closed, 35 open, 42 keys, 29 singletons, 45 edges)', flush=True)
