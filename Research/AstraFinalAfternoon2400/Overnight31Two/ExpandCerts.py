"""Discovery-only: extend the certified-prime set with every ECPP chain intermediate.

A chain row list for subject n ends at a 64-bit prime and certifies each
intermediate prime q = level(n,...); the suffix rows form a valid chain for q,
which ForestVerify.pc.level replays from the packet.  This expands the pool of
owner primes that can be certified without new ECPP generation.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from PivotCheck import C  # noqa: E402


def main():
    db = json.loads((HERE / 'ecpp_harvest.json').read_text())
    allp = set()
    bad = 0
    done = 0
    for k, rows in db.items():
        n = int(k)
        allp.add(n)
        try:
            cur = n
            for row in rows:
                if row[0] != cur:
                    raise ValueError('bad chain')
                cur = C.pc.level(*row)
                allp.add(cur)
                if cur < 2 ** 64:
                    break
            done += 1
        except Exception:
            bad += 1
        if done % 20000 == 0:
            print('chains', done, 'primes', len(allp), 'bad', bad, flush=True)
    (HERE / 'ecpp_all_primes.txt').write_text('\n'.join(map(str, sorted(allp))))
    print('chains', done, 'distinct certified primes', len(allp), 'bad', bad)


if __name__ == '__main__':
    main()
