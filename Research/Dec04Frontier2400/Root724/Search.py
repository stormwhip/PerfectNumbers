"""Bounded V22 discovery across the exact historical (7,24) first domain."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import time

from Replay import HERE, Q, HISTORY, domain

ROOT = HERE.parents[2]


def seed(f):
    return f'V22SEED1\nbound 2400\nexact 7 24\nexact {Q} {f}\nban 19\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers', type=int, default=3)
    p.add_argument('--seconds', type=int, default=10)
    p.add_argument('--nodes', type=int, default=50000)
    p.add_argument('--trial', type=int, default=50000)
    p.add_argument('--directory', default='pass1')
    p.add_argument('values', nargs='*', type=int)
    a = p.parse_args()
    if Path(a.directory).name != a.directory or a.directory in ('.','..'):
        p.error('directory must be one name within Work')
    work = HERE / 'Work' / a.directory
    work.mkdir(parents=True, exist_ok=True)

    def go(f):
        start = time.monotonic()
        s = (work / f'{f}.seed').relative_to(ROOT)
        t = s.with_suffix('.tree')
        (ROOT / s).write_text(seed(f), encoding='ascii')
        cmd = ['nice', '-n', '8', './.v22-local/ProofTreeV22', str(s), str(t),
               '--nodes', str(a.nodes), '--depth', '22', '--seconds', str(a.seconds),
               '--trial', str(a.trial), '--road', '5000', '--blocks', '--adaptive',
               '--propagate', '--price', '--supply', '--forest', '12', '--lte-supply',
               '--joint-lte', '--lte-reserve-parity']
        hint = ROOT / 'Research/Dec04Frontier2400/Root724/Work' / f'{f}.hints'
        if hint.is_file():
            cmd.extend(['--prime-candidates', str(hint)])
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if r.returncode not in (0, 3):
            raise RuntimeError((f, r.returncode, r.stdout, r.stderr))
        verify = subprocess.run([sys.executable, '-I', '-S', '-B',
                                 'Research/ProofTreeV22/Verify.py', str(s), str(t)],
                                cwd=ROOT, capture_output=True, text=True)
        want = 'PROVED' if r.returncode == 0 else 'OPEN'
        if verify.returncode or verify.stdout.strip() != want:
            raise RuntimeError((f, want, verify.returncode, verify.stdout, verify.stderr))
        print(f, round(time.monotonic() - start, 3), want, r.stdout.strip(), flush=True)

    values = set(domain()[0])
    requested = set(a.values) or values - HISTORY
    if not requested <= values:
        p.error('outside the known direct first domain')
    with ThreadPoolExecutor(a.workers) as pool:
        list(pool.map(go, sorted(requested, reverse=True)))


if __name__ == '__main__':
    main()
