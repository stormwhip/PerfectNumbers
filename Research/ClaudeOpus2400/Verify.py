"""Unified offline verifier for Research/ClaudeOpus2400.

Runs all five independent verification suites in sequence (stdlib only, no -O):
  1. (11,48) full-key independent replay (Verify1148.py -> PROVED_FULL_KEY, 19/19 first values)
  2. (7,12) new exact-cell & closed parent-prefix 12,2,66 replay (Verify712New.py)
  3. (31,268) 1/11 and 1/10 exact affine-box capacity, rebate grid, axis & origin (Verify31268.py)
  4. Transferable lemmas & batch experiments (JointCyclotomicBound.py)
  5. Updated global OpenFrontier.json bidirectional consistency check (UpdateLedger.py --check)

Usage:
  python -I -S -B -X int_max_str_digits=0 Research/ClaudeOpus2400/Verify.py
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(script, extra=()):
    t0 = time.time()
    cmd = [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0', str(script)] + list(extra)
    print('=== RUN', script.relative_to(HERE), ' '.join(extra), '===', flush=True)
    p = subprocess.run(cmd)
    if p.returncode != 0:
        raise SystemExit(f'FAILED {script.name} rc={p.returncode}')
    print(f'=== OK  {script.relative_to(HERE)} ({time.time()-t0:.1f}s) ===\n', flush=True)


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    t0 = time.time()
    run(HERE / 'Key1148' / 'Verify1148.py', ['--workers', '8'])
    run(HERE / 'Key712' / 'Verify712New.py')
    run(HERE / 'Key31268' / 'Verify31268.py', ['--workers', '16'])
    run(HERE / 'Theory' / 'JointCyclotomicBound.py')
    run(HERE / 'UpdateLedger.py', ['--check'])
    print(f'ALL CLAUDEOPUS2400 VERIFICATION SUITES PASSED ({time.time()-t0:.1f}s)', flush=True)
