"""Unified replay for Research/DualKeyBreakthrough2400.

Standard library only.  Each stage runs in its own interpreter so that a failure
cannot be masked by an earlier stage's state; the process exits non-zero on the
first failure.  Nothing here writes certificates except --write-frontier.

Usage:
    python -I -S -B Research/DualKeyBreakthrough2400/Verify.py          # fast set/结构 checks
    python -I -S -B Research/DualKeyBreakthrough2400/Verify.py --full   # add heavy replays
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAST = [
    ('Frontier.json consistent with receipts', [sys.executable, '-I', '-S', '-B', str(HERE/'Frontier.py')]),
    ('V: frozen shard/census reconstruction', [sys.executable, '-I', '-S', '-B', str(HERE/'V'/'Frozen.py')]),
    ('V: 7:34 single layer + second axis', [sys.executable, '-I', '-S', '-B', str(HERE/'V'/'SevenCheck.py')]),
    ('V: 31:268 exact-alpha rejects', [sys.executable, '-I', '-S', '-B', str(HERE/'V'/'EulerCheck.py')]),
    ('V: 44-key lemma scan', [sys.executable, '-I', '-S', '-B', str(HERE/'V'/'TheoryCheck.py')]),
]
FULL = [
    # The V entry already chains every isolated check, including the boosted
    # forest, the refund layer, both roughness tiers and the independent cutoff.
    ('V: full isolated chain', [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0', str(HERE/'V'/'Verify.py'), '--full']),
    ('A: third-axis domain', [sys.executable, '-I', '-S', '-B', str(HERE/'A'/'Verify.py')]),
    ('A: single-owner forest', [sys.executable, '-I', '-S', '-B', str(HERE/'A'/'Forest.py')]),
    ('A: boosted forest', [sys.executable, '-I', '-S', '-B', str(HERE/'A'/'Boost.py')]),
    ('D: per-alpha Euler screening', [sys.executable, '-I', '-S', '-B', str(HERE/'Literature'/'Euler.py')]),
    ('C: 44-key batch scan', [sys.executable, '-I', '-S', '-B', str(HERE/'Theory'/'Scan.py')]),
    ('C: order-slit layer', [sys.executable, '-I', '-S', '-B', str(HERE/'Theory'/'OrderSlit.py')]),
]

def main():
    assert __debug__, 'run without -O'
    stages = FAST + (FULL if '--full' in sys.argv else [])
    for name, cmd in stages:
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        tail = (proc.stdout or '').strip().splitlines()[-1:] or ['']
        print(('PASS ' if proc.returncode == 0 else 'FAIL ') + name + ' :: ' + tail[0][:120], flush=True)
        if proc.returncode:
            print((proc.stderr or '')[-2000:], file=sys.stderr)
            return 1
    frontier = json.loads((HERE/'Frontier.json').read_text(encoding='utf8'))
    results = json.loads((HERE/'Results.json').read_text(encoding='utf8'))
    assert frontier['baselineCommit'] == results['baselineCommit'] == '32fec6a0cdc70ac96ed735ed4d9f33f792b2554b'
    assert frontier['newFullKeys'] == results['newFullKeys']
    assert frontier['newClosedShards'] == results['newClosedShards']
    assert frontier['shardCounts'] == results['counts']
    seven = frontier['targetKeys']['7,34']
    one = frontier['targetKeys']['31,268']
    assert seven['thirdCellsRemaining'] == results['targets'][0]['remaining']
    assert seven['thirdCellsExcluded'] + seven['thirdCellsRemaining'] == seven['thirdCells']
    assert (seven['status'] == 'PROVED_FULL_KEY') == (seven['thirdCellsRemaining'] == 0)
    assert one['highDoublePositive']['union'] == results['targets'][1]['remaining']
    assert one['highDoublePositive']['union'] == len(one['highDoublePositive']['cells'])
    assert one['alphaOneScreening']['excluded'] + one['alphaOneScreening']['remaining'] == 27068
    assert one['highDoublePositive']['union'] == 25, one['highDoublePositive']['union']
    assert set(map(tuple, one['highDoublePositive']['cells'])) <= \
           set(map(tuple, one['highDoublePositive']['cellSets']['retention16']))
    # The registered ledger must be exactly the frozen relation minus the new keys.
    led = json.loads((HERE/'OpenFrontier.json').read_text(encoding='utf8'))
    for field in ('ClosedShards', 'OpenShards', 'DistinctKeys', 'SingletonShards'):
        assert led[field] == frontier['shardCounts'][{'ClosedShards': 'closed', 'OpenShards': 'open',
                                                     'DistinctKeys': 'keys', 'SingletonShards': 'singleton'}[field]]
    assert [list(k) for k in led['NewFullKeys']] == frontier['newFullKeys']
    print('PASS frontier/results/ledger agree: %d new key(s), %d/%d closed, %d open keys, '
          '7:34 %d/%d, 31:268 alpha>=5 %d cells (alpha=1 residual %d)'
          % (len(frontier['newFullKeys']), frontier['shardCounts']['closed'], 3072,
             frontier['shardCounts']['keys'], seven['thirdCellsRemaining'], seven['thirdCells'],
             one['highDoublePositive']['union'], one['alphaOneScreening']['remaining']))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
