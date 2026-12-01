"""Unified offline verifier for Research/GeminiMorning2400.

Runs all six independent verification suites in sequence (stdlib only, no -O, zero floats):
  1. (11,6) independent exact verification of 36 new fibers (21 -> 57/98 closed, 77 -> 41 residual)
  2. (7,12) dual-engine independent verification of 128 new exact cells & 3 closed parents
     (12,2,78, 42,10,88, 42,2,88: 58 -> 55 parents, 304 -> 176 cells)
  3. SharedSubtree systematic transfer engine, Root-Promotion ablation, 42-key cyclotomic atlas,
     and cross-key / cross-root (p=11 -> p=19) migrations
  4. (31,268) 1/9 exact affine-box capacity layer (VERIFIED_CONDITIONAL, 15/1/1 -> 7/1/1),
     exact AxisReserve(9) & AlphaTail(9), Squarefree-Cofactor Q < 10^586 (17 bins, 0 hits),
     and WholeGrid(586) alpha=1 reduction (24,346 -> 24,147, -199 cells)
  5. General Theory: Quadratic-Nonresidue Reflux Obstruction (p == 3 mod 4 => s = 0),
     sharpness counterexample audits, and (13,618) deterministic roughness R = 2*10^9 (1385 -> 1386)
  6. OpenFrontier.json bidirectional ledger consistency check

Usage:
  python -I -S -B -X int_max_str_digits=0 Research/GeminiMorning2400/Verify.py [--workers 16]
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
    workers = '16'
    if '--workers' in sys.argv:
        workers = sys.argv[sys.argv.index('--workers') + 1]
    t0 = time.time()
    run(HERE / 'Key11x6' / 'Verify11x6.py')
    run(HERE / 'Key7x12' / 'Verify7x12.py')
    run(HERE / 'SharedSubtree' / 'SharedSubtreeEngine.py')
    run(HERE / 'Key31x268' / 'Verify31x268.py', ['--workers', workers])
    run(HERE / 'Theory' / 'GeneralBounds.py', ['--workers', workers])
    run(HERE / 'LedgerCheck.py', ['--check'])
    print(f'ALL GEMINIMORNING2400 VERIFICATION SUITES PASSED ({time.time()-t0:.1f}s)', flush=True)
