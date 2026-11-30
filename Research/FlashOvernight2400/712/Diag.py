"""Diagnose growth stalls: print witness nodes and leftover structure (statistics only)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Growth import *

def diag(tag, head=64, steps=6, bad=()):
    import sympy
    cells = space()
    pk = cells[tag]
    s = state(pk, bad)
    fixed = set(s.rows) | set(s.bad)
    roots = discover_roots(s.D, fixed)
    print(tag, 'base digits', digits(s.base), 'roots', [(p, p.bit_length()) for p in roots], flush=True)
    ff = FF(s, roots, {}, head, record=True)
    for step in range(steps):
        lb, mark = ff.lower()
        print(f'step {step} digits {digits(lb)} owners {len(ff.owners)}', flush=True)
        if lb > B:
            break
        nodes = list(ff.witness(mark))
        shown = 0
        for z, f, C in nodes:
            if C <= 1:
                continue
            fac, rem = trial_factor(C)
            rb = rem.bit_length()
            info = 'rem=1' if rem == 1 else (f'rem={rb}b prime={sympy.isprime(rem)}' if rb <= 400 else f'rem={rb}b')
            print(f'  node z={z.bit_length()}b f={f} C={C.bit_length()}b fac={[(q.bit_length(),a) for q,a in fac.items()]} {info}', flush=True)
            shown += 1
            if shown >= 12:
                break
        # attach small factors exactly like grow()
        new = 0
        for z, f, C in nodes:
            if C <= 1:
                continue
            fac, rem = trial_factor(C)
            for q, a in fac.items():
                if q in ff.V or q in fixed:
                    continue
                if q < 2 ** 64 and prime_checker()(q):
                    if ff.add_owner(q, z):
                        new += 1
        print('  attached', new, flush=True)
        if new == 0:
            break

if __name__ == '__main__':
    assert __debug__
    diag(sys.argv[1] if len(sys.argv) > 1 else '12,2,78')
