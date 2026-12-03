"""Bounded discovery; use VerifyFibers.py for acceptance. Run under WSL/Linux."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parent))
from VerifyFibers import HERE, HISTORICAL, ROOT, domain, seed
from Verify import verify_summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--engine', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--seconds', type=int, default=8)
    p.add_argument('--nodes', type=int, default=40000)
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('firsts', nargs='*', type=int)
    args = p.parse_args()
    if not (1 <= args.workers <= 6 and 1 <= args.seconds <= 600 and 1 <= args.nodes <= 500000):
        p.error('invalid search resource caps')
    engine = args.engine.resolve(strict=True)
    out = args.out.resolve()
    if out == HERE / 'Certificates' or HERE / 'Certificates' in out.parents:
        p.error('discovery is forbidden from writing to the accepted certificate directory')
    out.mkdir(parents=True, exist_ok=True)
    existing = {int(x.stem) for x in (HERE/'Certificates').glob('*.tree')}
    live = set(domain()[0]) - HISTORICAL - existing
    requested = args.firsts or sorted(live, reverse=True)
    if not set(requested) <= live or len(set(requested)) != len(requested):
        p.error('firsts must be distinct and within the current exact residual')

    def job(f):
        s, t = out/f'{f}.seed', out/f'{f}.tree'
        s.write_text(seed(f), encoding='ascii')
        start = monotonic()
        result = subprocess.run([str(engine), str(s), str(t), '--seconds', str(args.seconds),
                                 '--nodes', str(args.nodes), '--trial', '50000', '--depth', '21',
                                 '--road', '5000', '--blocks', '--adaptive', '--propagate', '--supply',
                                 '--price', '--forest', '12', '--lte-supply', '--joint-lte',
                                 '--lte-reserve-parity'], cwd=ROOT, check=False, capture_output=True, text=True)
        if result.returncode not in (0,3):
            raise ValueError(f'{f}: engine failed: {result.stderr}')
        summary = verify_summary(seed(f), t.read_text(encoding='ascii'), collect_open=False)
        if summary.proved != (result.returncode == 0):
            raise ValueError(f'{f}: cold status differs from discovery')
        return (f, 'PROVED' if summary.proved else 'OPEN', summary.closed_leaves,
                summary.open_leaves, round(monotonic()-start, 3))

    with ThreadPoolExecutor(args.workers) as pool:
        for result in pool.map(job, requested):
            print(*result, flush=True)


if __name__ == '__main__':
    main()
