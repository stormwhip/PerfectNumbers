"""ECPP: repo generator (discovery side only; needs plain python + sympy), with timeout guard."""
import sys, json, subprocess, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Overnight31Two'))
from EcppGen import make_chain  # noqa: E402

FAILED = {}


def gen_chain_raw(n, maxdepth=60):
    try:
        return make_chain(n, maxdepth=maxdepth)
    except Exception:
        return None


def gen_chain(n, timeout=180):
    """Certify n in a subprocess (so a pathological chain cannot hang the run)."""
    key = str(n)
    if key in FAILED:
        return None
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable, str(HERE / 'EcppWorker.py'), key],
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        FAILED[key] = 'timeout'
        print(f'     ecpp timeout {n.bit_length()}b after {timeout}s', flush=True)
        return None
    if p.returncode != 0:
        FAILED[key] = 'fail'
        return None
    for line in p.stdout.splitlines():
        if line.startswith('{'):
            rows = json.loads(line)['rows']
            print(f'     ecpp ok {n.bit_length()}b in {time.time()-t0:.0f}s depth {len(rows)}', flush=True)
            return rows
    FAILED[key] = 'parse'
    return None


if __name__ == '__main__':
    import sympy
    for bits in map(int, sys.argv[1:]):
        n = int(sympy.randprime(2 ** (bits - 1), 2 ** bits))
        t0 = time.time()
        rows = gen_chain(n)
        print(bits, 'ok' if rows else 'FAIL', round(time.time() - t0, 1), 'depth', len(rows) if rows else None)
