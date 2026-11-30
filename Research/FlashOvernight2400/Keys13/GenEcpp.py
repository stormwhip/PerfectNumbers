"""Generate ECPP chains (Atkin-Goldwasser-Kilian rows) for bank-supplied large
prime roots of root-13 cyclotomic blocks.  Discovery-side; chains are replayed
by the frozen projective verifier (Compose.pc.level) inside Verify13.py.
Writes only under Keys13/ecpp/.
"""
import argparse
import gzip
import json
import sys
import time
from hashlib import sha256
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
R = ROOT / 'Research'
sys.path[:0] = [str(H), str(R / 'AstraFinalAfternoon2400/Overnight31Two')]
from Grow13 import (FACTORS, PIVOTS, domain, divisors, cyc, bank_factors,  # noqa: E402
                    proof_kind, prime64)
from EcppGen import make_chain  # noqa: E402
import sympy  # noqa: E402


def open_fibers(key):
    p, e = map(int, key.split(':'))
    cov = json.loads((R / 'AstraFinalAfternoon2400/ElevenThirteen/'
                      'ForestCoverage.json').read_bytes())
    live = list(domain(p, e)[0])
    acc = set(cov[key]['accepted'])
    if key == '13:6':
        acc.update((124, 150))
    return p, e, sorted(set(live) - acc)


def collect(key, trial_primes=None):
    """All bank-listed prime roots of Phi_d(q) for d | f+1, verified exactly."""
    p, e, fs = open_fibers(key)
    q = PIVOTS[p, e]
    out = {}
    for f in fs:
        for d in divisors(f + 1):
            if d == 1:
                continue
            blk = cyc(q, d)
            for z in bank_factors(q, d):
                if z > 2 and blk % z == 0 and sympy.isprime(z):
                    out[z] = out.get(z, 0) + 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--key', default='13:6')
    ap.add_argument('--max-bits', type=int, default=280)
    ap.add_argument('--budget', type=float, default=900.0)
    ap.add_argument('--limit', type=int, default=10**6)
    a = ap.parse_args()
    (H / 'ecpp').mkdir(exist_ok=True)
    cand = collect(a.key)
    todo = []
    for z in sorted(cand, key=lambda z: z.bit_length()):
        if z < 2**64:
            continue
        if proof_kind(z) is not None:
            continue
        if z.bit_length() > a.max_bits:
            continue
        todo.append(z)
    print('bank roots', len(cand), 'need chains', len(todo),
          'bits', [z.bit_length() for z in todo], flush=True)
    t0 = time.time()
    ok = bad = 0
    for z in todo:
        if time.time() - t0 > a.budget:
            print('budget exhausted', flush=True)
            break
        t = time.time()
        rows = make_chain(z, maxdepth=40, limit=a.limit)
        if rows is None:
            bad += 1
            print('FAIL', z.bit_length(), 'bits', round(time.time() - t, 2), flush=True)
            continue
        key = sha256(str(z).encode()).hexdigest()[:24]
        (H / 'ecpp' / (key + '.json.gz')).write_bytes(
            gzip.compress(json.dumps(rows, separators=(',', ':')).encode(), mtime=0))
        ok += 1
        print('OK', z.bit_length(), 'bits depth', len(rows),
              round(time.time() - t, 2), flush=True)
    print('generated', ok, 'failed', bad, 'in', round(time.time() - t0, 1), flush=True)


if __name__ == '__main__':
    main()
