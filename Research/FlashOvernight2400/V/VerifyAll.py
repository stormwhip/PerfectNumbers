"""V unified offline verification entry for FlashOvernight2400.

Runs the independent V checkers (each derived from frozen inputs; no author module is
imported by the checkers themselves) in fresh interpreters.  The process exits non-zero
if any stage fails or if a stage that should exist is missing.

Stages:
  baseline         V/VerifyBaseline.py             3072-shard / 43-key ledger reconstruction
  lemmaI           V/ScanIndep.py                  Lemma I rough-block square completion, 43 keys
  reserve-cells    V/CapacityIndep.py --part R     (31,268) 1/10, 1/11 cell residual sets
  reserve-windows  V/CapacityIndep.py --part W     window rebuild + sampled direct exclusion
                                                   [slow: skipped by --fast]
  keys3            V/Keys3Indep.py                 root-3 package: (3,856) 214 survivors,
                                                   (3,6)/(3,12) residual numbers
  keys1930         V/Keys1930Indep.py              (19,30) 214-cell package
  keys11           V/Keys11Indep.py                (11,48) packet: 32 cells + 86 aux cells
  batch            V/BatchIndep.py --skip-price    (19,46) q^6 closed cells
  keys712          V/Keys712Indep.py               (7,12) exact sub-prefix package
  batch-price      V/BatchIndep.py                 additionally replays the q^10 price layer
                                                   [slow: only with --full-price]

--fast runs the non-slow stages concurrently (4 workers).  The full/slow mode is
sequential.  Exit code 0 only if every applicable stage passes.

Usage:
  python -I -S -B -X int_max_str_digits=0 VerifyAll.py --fast
  python -I -S -B -X int_max_str_digits=0 VerifyAll.py
  python -I -S -B -X int_max_str_digits=0 VerifyAll.py --full-price
"""
import concurrent.futures
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FLASH = ROOT / 'Research' / 'FlashOvernight2400'
PY = [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0']
TIMEOUT = 3600


def stage(name, script, args=(), requires=None, slow=False):
    return dict(name=name, script=script, args=list(args), requires=requires, slow=slow)


def run_stage(st):
    path = HERE / st['script']
    cmd = PY + [str(path)] + st['args']
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, cwd=str(ROOT), timeout=TIMEOUT)
        ok = proc.returncode == 0
    except subprocess.TimeoutExpired:
        ok = False
    dt = time.time() - t0
    print('%s %-16s (%6.1fs)' % ('PASS' if ok else 'FAIL', st['name'], dt), flush=True)
    return st['name'], ok


def main():
    assert __debug__, 'run without -O'
    fast = '--fast' in sys.argv
    full_price = '--full-price' in sys.argv
    stages = [
        stage('baseline', 'VerifyBaseline.py'),
        stage('lemmaI', 'ScanIndep.py'),
        stage('reserve-cells', 'CapacityIndep.py', ['--part', 'R']),
        stage('reserve-windows', 'CapacityIndep.py', ['--part', 'W', '--samples', '30'],
              slow=True),
        stage('keys3', 'Keys3Indep.py', requires=FLASH / 'Keys3' / 'Summary.json'),
        stage('keys1930', 'Keys1930Indep.py',
              requires=FLASH / 'Keys1930' / 'certs' / 'closed.json'),
        stage('keys11', 'Keys11Indep.py', requires=FLASH / 'Keys11' / 'Residual.json'),
        stage('batch', 'BatchIndep.py', ['--skip-price'],
              requires=FLASH / 'Batch' / 'certs' / 'cert46_q6_closed.json'),
        stage('keys712', 'Keys712Indep.py', requires=FLASH / '712' / 'certs'),
        stage('batch-price', 'BatchIndep.py', slow=True),
    ]
    todo = []
    for st in stages:
        if st['slow'] and fast:
            print('SKIP %-16s (slow stage, --fast)' % st['name'], flush=True)
            continue
        if st['name'] == 'batch-price' and not full_price:
            print('SKIP %-16s (use --full-price)' % st['name'], flush=True)
            continue
        path = HERE / st['script']
        if not path.exists():
            if st['requires'] is not None and Path(st['requires']).exists():
                print('FAIL %-16s missing checker %s' % (st['name'], path.name))
                todo.append(dict(st, missing=True))
            else:
                print('SKIP %-16s (package not published yet)' % st['name'], flush=True)
            continue
        if st['requires'] is not None and not Path(st['requires']).exists():
            print('SKIP %-16s (certificate not published yet)' % st['name'], flush=True)
            continue
        todo.append(st)
    print('RUN  %d stage(s)%s' % (len(todo), ' concurrently' if fast else ' sequentially'),
          flush=True)
    t0 = time.time()
    results = []
    if fast:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            futs = {ex.submit(run_stage, st): st for st in todo if not st.get('missing')}
            for st in todo:
                if st.get('missing'):
                    results.append((st['name'], False))
            for fut in concurrent.futures.as_completed(futs):
                results.append(fut.result())
    else:
        for st in todo:
            results.append(run_stage(st) if not st.get('missing') else (st['name'], False))
    bad = [n for n, ok in results if not ok]
    print('\nV/VerifyAll summary: %d stage(s) run, %d failed, wall %.1fs'
          % (len(results), len(bad), time.time() - t0), flush=True)
    if bad:
        print('FAILED STAGES: ' + ', '.join(sorted(bad)))
        return 1
    print('RESULT: PASS (all applicable independent V stages passed)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
