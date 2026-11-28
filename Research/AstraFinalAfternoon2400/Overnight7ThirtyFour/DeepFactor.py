"""Discovery: deep partial factorisation of a specific list of sigma emissions.

Appends discovered prime factors to Work/factor_cache.json so that FastGrow can
attach them on the next growth pass.
"""
import json
import sys
import time
from pathlib import Path

sys.setrecursionlimit(300000)
R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from FactorOracle import factor_partial
from FastForest import sigma_odd

HERE = Path(__file__).resolve().parent
CACHE = HERE / 'Work' / 'factor_cache.json'


def main(emissions, budget):
    cache = {}
    if CACHE.exists():
        cache = json.loads(CACHE.read_text())
    for z, f in emissions:
        key = f'{z},{f}'
        old = cache.get(key, [])
        new = factor_partial(sigma_odd(z, f), budget)
        merged = sorted(set(old) | set(new))
        cache[key] = merged
        print('z bits %3d f %3d  added %d  total %d' %
              (z.bit_length(), f, len(set(merged) - set(old)), len(merged)),
              flush=True)
        CACHE.write_text(json.dumps(cache, separators=(',', ':')))
    print('saved', CACHE, flush=True)


if __name__ == '__main__':
    spec = json.loads(Path(sys.argv[1]).read_text())
    budget = int(sys.argv[2]) if len(sys.argv) > 2 else 240
    emissions = [(int(z), int(f)) for z, f in spec]
    main(emissions, budget)
