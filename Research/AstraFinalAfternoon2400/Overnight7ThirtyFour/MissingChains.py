"""List large primes used by sealed certs that lack a harvested ECPP chain."""
import gzip
import json
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
T = 77192844961
CAP = int(sys.argv[1]) if len(sys.argv) > 1 else 8_000_000


def main():
    need = set()
    for p in (HERE / 'Work/certs').glob('*.json'):
        d = json.loads(p.read_text())
        if not (d.get('bound_C', 0) > 2400 and d.get('bound_absence', 0) > 2400):
            continue
        need.update(int(q) for q in d['roots'])
        for q, z in d['owners']:
            need.add(int(q))
            need.add(int(z))
    need = {q for q in need if q >= 2 ** 64}
    print('covered certs', sum(1 for p in (HERE / 'Work/certs').glob('*.json')
                               if json.loads(p.read_text()).get('bound_C', 0) > 2400),
          'needed', len(need), flush=True)
    found = set()
    files = [f for f in R.rglob('*.json.gz') if f.stat().st_size <= CAP]
    print('files', len(files), 'cap', CAP, flush=True)
    t0 = time.time()
    for i, path in enumerate(files):
        try:
            d = json.loads(gzip.decompress(path.read_bytes()))
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        stack = [d]
        n = 0
        while stack and n < 100:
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
                    if kk in need:
                        found.add(kk)
            for key in ('tree', 'cases', 'leaf', 'rows', 'row', 'records'):
                v = obj.get(key)
                if isinstance(v, dict):
                    stack.append(v)
                elif isinstance(v, list):
                    stack.extend(x for x in v[:100] if isinstance(x, dict))
        if i and i % 4000 == 0:
            print('..', i, 'found', len(found), '/', len(need),
                  '%.0fs' % (time.time() - t0), flush=True)
    missing = sorted(need - found)
    print('found', len(found), 'missing', len(missing), flush=True)
    for q in missing:
        print('  p bits', q.bit_length(), 'p-1 bits', (q - 1).bit_length(), q)
    (HERE / 'Work' / 'Missing2.json').write_text(json.dumps(missing))


if __name__ == '__main__':
    main()
