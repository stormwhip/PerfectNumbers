"""Harvest every available ECPP chain in the repository (size-capped)."""
import gzip
import json
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
OUT = Path(__file__).resolve().parent / 'ecpp_all.json'
CAP = 6_000_000
SKIP = {'AstraFinalAfternoon2400/Overnight7ThirtyFour'}


def main():
    ecpp = {}
    files = [f for f in R.rglob('*.json.gz')
             if f.stat().st_size <= CAP
             and not any(str(f).replace('\\', '/').endswith(s) or
                         s in str(f).replace('\\', '/') for s in SKIP)]
    print('files', len(files), flush=True)
    t0 = time.time()
    bad = 0
    for i, path in enumerate(files):
        try:
            d = json.loads(gzip.decompress(path.read_bytes()))
        except Exception:
            bad += 1
            continue
        if not isinstance(d, dict):
            continue
        # hunt for ecpp dicts anywhere shallow
        stack = [d]
        n = 0
        while stack and n < 50:
            obj = stack.pop()
            n += 1
            if not isinstance(obj, dict):
                continue
            ec = obj.get('ecpp')
            if isinstance(ec, dict):
                for k, v in ec.items():
                    try:
                        kk = int(k)
                    except Exception:
                        continue
                    if kk >= 2 ** 64 and kk not in ecpp:
                        ecpp[kk] = v
            for key in ('tree', 'cases', 'leaf', 'rows', 'row', 'records'):
                v = obj.get(key)
                if isinstance(v, dict):
                    stack.append(v)
                elif isinstance(v, list):
                    stack.extend(x for x in v[:200] if isinstance(x, dict))
        if i and i % 2000 == 0:
            print('..', i, 'ecpp', len(ecpp), '%.0fs' % (time.time() - t0),
                  flush=True)
    print('done', len(files), 'bad', bad, 'ecpp', len(ecpp),
          '%.1fs' % (time.time() - t0), flush=True)
    OUT.write_text(json.dumps({'ecpp_keys': sorted(str(k) for k in ecpp)}))


if __name__ == '__main__':
    main()
