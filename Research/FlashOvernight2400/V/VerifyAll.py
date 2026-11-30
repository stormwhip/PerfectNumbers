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
  keys3            V/Keys3Indep.py                 root-3 package: (3,856) 215/214 survivors,
                                                   (3,6)/(3,12) residual numbers
  keys1930         V/Keys1930Indep.py              (19,30) 214-cell package [if closed.json]
  keys11           V/Keys11Indep.py                (11,48) cell package [if certs/]
  batch            V/BatchIndep.py --skip-price    (19,46) q^6 closed cells [--full-price opt]
  keys712          V/Keys712Indep.py               (7,12) package [if present]
  batch-price      V/BatchIndep.py                 additionally replays the q^10 price layer
                                                   [slow: only with --full-price]

Usage:
  python -I -S -B -X int_max_str_digits=0 VerifyAll.py            # all applicable (slow)
  python -I -S -B -X int_max_str_digits=0 VerifyAll.py --fast     # skip slow stages
  python -I -S -B -X int_max_str_digits=0 VerifyAll.py --full-price  # include q^10 price replay
Exit code 0 only if every applicable stage passes.
"""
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
        stage('keys11', 'Keys11Indep.py', requires=FLASH / 'Keys11' / 'certs'),
        stage('batch', 'BatchIndep.py', ['--skip-price'],
              requires=FLASH / 'Batch' / 'certs' / 'cert46_q6_closed.json'),
        stage('keys712', 'Keys712Indep.py', requires=FLASH / '712' / 'certs'),
        stage('batch-price', 'BatchIndep.py', slow=True),
    ]
    results = []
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
                results.append((st['name'], False))
            else:
                print('SKIP %-16s (package not published yet)' % st['name'], flush=True)
            continue
        if st['requires'] is not None and not Path(st['requires']).exists():
            print('SKIP %-16s (certificate not published yet)' % st['name'], flush=True)
            continue
        cmd = PY + [str(path)] + st['args']
        print('RUN  %-16s %s' % (st['name'], ' '.join([path.name] + st['args'])), flush=True)
        t0 = time.time()
        try:
            proc = subprocess.run(cmd, cwd=str(ROOT), timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            print('FAIL %-16s timeout after %ds' % (st['name'], TIMEOUT))
            results.append((st['name'], False))
            continue
        ok = proc.returncode == 0
        print('%s %-16s (%.1fs)' % ('PASS' if ok else 'FAIL', st['name'], time.time() - t0),
              flush=True)
        results.append((st['name'], ok))

    bad = [n for n, ok in results if not ok]
    print('\nV/VerifyAll summary: %d stage(s) run, %d failed'
          % (len(results), len(bad)), flush=True)
    if bad:
        print('FAILED STAGES: ' + ', '.join(bad))
        return 1
    print('RESULT: PASS (all applicable independent V stages passed)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
