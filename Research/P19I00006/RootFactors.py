"""Discovery: read-only local bank and bounded integer factoring for root sigma rows."""
import json
from pathlib import Path
import sys
from sympy import cyclotomic_poly, divisors, factorint, isprime

HERE = Path(__file__).resolve().parent
R = HERE.parent
sys.path[:0] = [str(R / x) for x in ('Dec04Frontier2400/LowKeys', 'AstraFinalAfternoon2400/Overnight1116')]
from Prepare import Q19, domain
from DiscoverForests import Bank


def main():
    bank = Bank()
    out = HERE.parents[1] / '.v22-local' / 'p19-screen'
    out.mkdir(parents=True, exist_ok=True)
    chosen = list(map(int, sys.argv[1:])) or domain(19, Q19)[0]
    known = {}
    for f in chosen:
        roots, residual = {}, []
        for d in divisors(f+1)[1:]:
            if d not in known:
                n = int(cyclotomic_poly(d, Q19))
                factors = {}
                for p in sorted(set(bank.lookup(f'{Q19} {d}'))):
                    if p < 2 or n % p or not isprime(p):
                        continue
                    while n % p == 0:
                        n //= p
                        factors[p] = factors.get(p, 0) + 1
                for p, e in factorint(n, limit=20000, use_ecm=False).items():
                    if isprime(p):
                        n //= int(p)**e
                        factors[int(p)] = factors.get(int(p), 0) + e
                known[d] = factors, n
            factors, n = known[d]
            for p, e in factors.items():
                if p != 2:
                    roots[p] = roots.get(p, 0) + e
            if n != 1:
                residual.append((d, n))
        (out / f'{f}.factors.json').write_text(json.dumps(dict(roots=roots, residual=residual))+'\n', encoding='ascii')
        (out / f'{f}.allow').write_text(''.join(f'{x}\n' for x in [Q19]+sorted(p for p in roots if p >= 2**64)), encoding='ascii')
        (out / f'{f}.hints').write_text(''.join(f'{x}\n' for x in sorted(p for p in roots if p < 2**64)), encoding='ascii')
        print(f, roots, [(d, len(str(n))) for d, n in residual], flush=True)


if __name__ == '__main__':
    main()
