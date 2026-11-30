"""Unified offline verification entry for Research/FlashOvernight2400.

    python -I -S -B Research/FlashOvernight2400/Verify.py            # fast: ledger + results/ledger consistency
    python -I -S -B Research/FlashOvernight2400/Verify.py --full     # + declared sub-verifiers + frozen baseline check

Every stage is a separate interpreter; exit non-zero on the first failure.
No writes except none.  Standard library only.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PY = [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0']
BASE = '4793cb5a3b215cb25e11f051a7e8c4a1281b7575'


def run(name, cmd, cwd=ROOT):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    tail = (proc.stdout or '').strip().splitlines()[-1:] or ['']
    ok = proc.returncode == 0
    print(('PASS ' if ok else 'FAIL ') + name + ' :: ' + tail[0][:160], flush=True)
    if not ok:
        sys.stderr.write((proc.stderr or '')[-3000:] + '\n')
        raise SystemExit(1)
    return proc.stdout or ''


def load(p):
    return json.loads(p.read_text(encoding='utf8'))


def main():
    assert __debug__, 'run without -O'
    full = '--full' in sys.argv
    # 1. Exact reproduction of the frozen ledger from the census (no new keys).
    run('ledger reproduction (no-op)', PY + [str(HERE / 'Ledger.py')])
    # 2. Results <-> ledger consistency, if results are published.
    results_p = HERE / 'Results.json'
    frontier_p = HERE / 'OpenFrontier.json'
    if results_p.exists() or frontier_p.exists():
        assert results_p.exists() and frontier_p.exists(), 'Results.json and OpenFrontier.json must ship together'
        res, led = load(results_p), load(frontier_p)
        assert res.get('BaselineCommit') == BASE, res.get('BaselineCommit')
        assert led.get('BaselineCommit') == BASE
        assert led['NewFullKeys'] == [list(k) for k in res['NewFullKeys']], 'new full keys disagree'
        assert led['NewClosedShards'] == res['NewClosedShards'], 'new closed shards disagree'
        c = res['Counts']
        assert (led['ClosedShards'], led['OpenShards'], led['DistinctKeys'], led['SingletonShards'],
                led['Links']) == (c['Closed'], c['Open'], c['DistinctKeys'], c['Singleton'], c['Links'])
        # recompute the ledger from the frozen input plus declared new keys
        keys = [f"{p},{e}" for p, e in res['NewFullKeys']]
        out = run('ledger delta recomputation', PY + [str(HERE / 'Ledger.py'), *keys])
        assert f"REPRODUCE OK {c['Closed']} / 3072" in out, out
        assert f"open {c['Open']} keys" in out or f'open {c["Open"]}' in out, out
        print('PASS results/ledger agree: %d new key(s), %d/%d closed, %d open keys, %d open shards'
              % (len(res['NewFullKeys']), c['Closed'], 3072, c['DistinctKeys'], c['Open']), flush=True)
        for v in res.get('Verifiers', []):
            if full or v.get('fast'):
                run('declared: ' + v['name'], PY + [str(ROOT / v['script']), *v.get('args', [])])
    if full:
        # 3. The frozen baseline itself must still replay (fast chain only).
        run('frozen baseline fast chain', PY + [str(ROOT / 'Research/DualKeyBreakthrough2400/Verify.py')])
    print('FLASH-OVERNIGHT VERIFY: PASS', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
