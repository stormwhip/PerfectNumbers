"""Recon 4: classify the D(h) factorizations; composite cofactors for h=12,36; ecpp coverage."""
import gzip
import json
import sys
import time
from math import gcd
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
E, P = 18, 4534166740403
H = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]


def sig(z, h):
    return (z ** (h + 1) - 1) // (z - 1)


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def main():
    import sympy
    data = json.loads((HERE / 'factoring718.json').read_text(encoding='utf-8'))
    # packet ecpp bank
    pkt = json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))
    bank = set(pkt['ecpp'].keys())
    # also other forest packets' ecpp
    for pat in ('NightSevenForest/Release/*.json.gz', 'FinalNight2400/LowSeven/*.json.gz'):
        for f in sorted(R.glob(pat)):
            try:
                d = json.loads(gzip.decompress(f.read_bytes()))
            except Exception:
                continue
            if isinstance(d, dict):
                bank.update(map(str, d.get('ecpp', {})))
    print('ecpp bank size', len(bank), flush=True)
    summary = {}
    for h in H:
        rec = data[str(h)]
        facs = [(int(q), int(a)) for q, a in rec['factors']]
        def isprime(q):
            if q < 2 ** 64:
                return sympy.isprime(q)
            return sympy.isprime(q)
        primes = [q for q, a in facs if isprime(q)]
        comps = [q for q, a in facs if not isprime(q)]
        print('h=%2d Ddigits=%4d  primes=%d comps=%d' % (h, rec['D_digits'], len(primes), len(comps)), flush=True)
        for q in primes:
            print('    P%4d digits  ecpp=%s' % (len(str(q)), str(q) in bank), flush=True)
        for q in comps:
            print('    C%4d digits composite' % len(str(q)), flush=True)
        summary[str(h)] = {'D_digits': rec['D_digits'],
                           'primes': [[str(q), int(a)] for q, a in facs if isprime(q)],
                           'composites': [str(q) for q in comps]}
        # attempt ecm on composite cofactors (time-boxed)
        for q in comps:
            if len(str(q)) > 200:
                print('    skip ecm (too large)', flush=True)
                continue
            t0 = time.time()
            try:
                from sympy.ntheory import ecm as _ecm
                res = _ecm(q, B1=11000, B2=110000, max_curve=100, seed=1)
                got = [int(f) for f in res if 1 < int(f) < q]
                print('    ecm', len(str(q)), 'digits ->', [len(str(f)) for f in got],
                      'sec', round(time.time() - t0, 1), flush=True)
                if got:
                    for f in got:
                        if sympy.isprime(f):
                            summary[str(h)]['primes'].append([str(f), 1])
            except Exception as ex:
                print('    ecm failed', type(ex).__name__, ex, flush=True)
    (HERE / 'factoring718b.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')
    print('wrote factoring718b.json')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
