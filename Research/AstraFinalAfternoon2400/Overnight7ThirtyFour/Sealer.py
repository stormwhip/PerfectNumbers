"""Seal the Overnight7ThirtyFour covering packet: assemble per-first forests with
authentication material (harvested ECPP chains + fresh Pocklington certificates).

Discovery/packing only; Verify.py is the acceptance input.
"""
import gzip
import json
import sys
import time
from pathlib import Path

import sympy

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
WORK = HERE / 'Work'
CERTS = WORK / 'certs'
T = 77192844961
HEAD = 64
CAP = 8_000_000


def needed_primes(records):
    need = set()
    for rec in records:
        t = rec['tree']
        need.update(int(p) for p in t['roots'])
        for q, z in t['owners']:
            need.add(int(q))
            need.add(int(z))
    return {p for p in need if p >= 2 ** 64}


def harvest_chains(need):
    found = {}
    files = [f for f in R.rglob('*.json.gz') if f.stat().st_size <= CAP]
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
        stack = [d]
        seen_obj = 0
        while stack:
            obj = stack.pop()
            if not isinstance(obj, dict):
                continue
            seen_obj += 1
            if seen_obj > 400:
                break
            ec = obj.get('ecpp')
            if isinstance(ec, dict):
                for k, v in ec.items():
                    try:
                        kk = int(k)
                    except Exception:
                        continue
                    if kk in need and kk not in found:
                        found[kk] = v
            for key in ('tree', 'cases', 'leaf', 'rows', 'row', 'records'):
                v = obj.get(key)
                if isinstance(v, dict):
                    stack.append(v)
                elif isinstance(v, list):
                    stack.extend(x for x in v[:100] if isinstance(x, dict))
        if len(found) == len(need):
            break
        if i and i % 3000 == 0:
            print('.. %d files, chains %d/%d, %.0fs'
                  % (i, len(found), len(need), time.time() - t0), flush=True)
    print('harvest done files', len(files), 'bad', bad,
          'chains %d/%d %.0fs' % (len(found), len(need), time.time() - t0),
          flush=True)
    return found


def pocklington(p, cache):
    """Return {'factors': [[q,e]], 'witness': {q:a}} proving p prime (p>=2^64)."""
    if p in cache:
        return cache[p]
    fac = sympy.factorint(p - 1)
    factors = [[int(q), int(e)] for q, e in sorted(fac.items())]
    wit = {}
    for q, _e in factors:
        q = int(q)
        for a in range(2, 200):
            if pow(a, p - 1, p) != 1:
                continue
            if sympy.gcd(pow(a, (p - 1) // q, p) - 1, p) == 1:
                wit[str(q)] = a
                break
        else:
            raise RuntimeError('no Lucas witness for %d / %d' % (p, q))
    rec = {'factors': factors, 'witness': wit}
    cache[p] = rec
    return rec


def main():
    certs = {}
    for p in sorted(CERTS.glob('*.json')):
        d = json.loads(p.read_text())
        f = d['f']
        if d.get('bound_C', 0) > 2400 and d.get('bound_absence', 0) > 2400:
            certs[f] = d
        else:
            print('skip non-strict cert f=%d bounds %s/%s'
                  % (f, d.get('bound_C'), d.get('bound_absence')), flush=True)
    open_firsts = [f for f in (1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40,
                               42, 46, 52, 58, 60, 66, 72, 78) if f not in certs]
    if not certs:
        raise SystemExit('no certificates to seal')
    records = []
    for f in sorted(certs):
        d = certs[f]
        records.append({
            'f': f,
            'P': [[7, 34], [T, f]],
            'bad': [19],
            'tree': {'type': 'forest', 'roots': d['roots'],
                     'owners': d['owners'],
                     'head': int(d.get('head', HEAD))},
        })
    need = needed_primes(records)
    print('records', len(records), 'open firsts', open_firsts,
          'needed large primes', len(need), flush=True)
    chains = harvest_chains(need)
    missing = sorted(need - set(chains))
    print('missing chains', len(missing), flush=True)
    pock = {}
    pock_file = WORK / 'Pock.json'
    if pock_file.exists():
        pock = {int(k): v for k, v in json.loads(pock_file.read_text()).items()}
        print('loaded existing pocklington', len(pock), flush=True)
    from Pock import pocklington
    for p in missing:
        if p in pock:
            continue
        try:
            pocklington(p, set(chains), pock, budget=120.0)
        except Exception as exc:
            print('POCKLINGTON ERROR', p, p.bit_length(), exc, flush=True)
    still = [p for p in missing if p not in pock]
    print('pocklington', len(pock), 'still missing', len(still), flush=True)
    for p in still:
        print('  UNSEALED', p, p.bit_length(), flush=True)
    if still:
        (WORK / 'still_missing.json').write_text(json.dumps(still))
        raise SystemExit('cannot seal: %d primes lack authentication' % len(still))
    doc = {
        'key': [7, 34],
        'ban': [19],
        'open': open_firsts,
        'records': records,
        'ecpp': {str(p): chains[p] for p in sorted(chains)},
        'pocklington': {str(p): pock[p] for p in sorted(pock)},
    }
    raw = gzip.compress(json.dumps(doc, separators=(',', ':')).encode(), 9)
    tag = sys.argv[1] if len(sys.argv) > 1 else ''
    out = HERE / f'Sealed7x34{tag}.json.gz'
    out.write_bytes(raw)
    from hashlib import sha256
    print('wrote', out, 'bytes', len(raw), 'sha256', sha256(raw).hexdigest(),
          flush=True)
    print('ECPP', len(chains), 'Pocklington', len(pock),
          'COMPLETE' if not open_firsts else 'PARTIAL', flush=True)


if __name__ == '__main__':
    main()
