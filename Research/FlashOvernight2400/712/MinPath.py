"""Inspect the min path of a stalled growth state: witness nodes and their C sizes."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Growth import *
from Certify import load_pk
import sympy

def inspect(name):
    rec = json.loads(Path(name).read_bytes())
    P = load_pk(rec)
    s = state(P, tuple(b for b in rec.get('bad', []) if b != 19))
    roots = rec['roots']
    owners = {int(q): int(z) for q, z in rec['added']}
    ff = FF(s, roots, owners, rec['head'], record=True)
    lb, mark = ff.lower()
    print('digits', digits(lb), 'roots', [(r, r.bit_length()) for r in roots], 'mark', mark)
    nodes = list(ff.witness(mark))
    print('witness nodes', len(nodes))
    for z, f, C in nodes:
        if C > 1:
            info = f'C={C.bit_length()}b'
            if C >= 2 ** 64:
                info += f' prime={sympy.isprime(C)}'
                if not sympy.isprime(C):
                    fac, rem = trial_factor(C)
                    info += f' fac<1e6={[q.bit_length() for q in fac]} rem={rem.bit_length()}b'
            print(f'  z={z.bit_length():4d}b f={f:3d} {info}')
    # per-root node values
    print('per-root node(0) bits', [(r, ff.node(r, ff.c[r], 0).bit_length()) for r in roots])

if __name__ == '__main__':
    assert __debug__
    for name in sys.argv[1:]:
        inspect(name)
