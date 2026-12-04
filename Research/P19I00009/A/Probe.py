"""Search-only characterization of the certified factors of each compelled output block."""
from Scope import HERE, BASE, V, cases
from math import gcd, isqrt
from collections import Counter
from functools import cache
import json
import sys
import gmpy2

w = HERE / 'Work'
registry = json.loads((w / 'HistoricalRegistry.json').read_bytes())
candidates = set(map(int, registry))
for p in w.glob('*.hints'):
    candidates.update(map(int, p.read_text().split()))
candidates.update(p for p in range(3, 75000, 2) if gmpy2.is_prime(p))
@cache
def factor(n):
    out = []
    for p in sorted(candidates):
        if n == 1: break
        if n % p == 0:
            n, v = gmpy2.remove(n, p)
            out.append((p,v))
    return out, n
for name, s, _ in cases():
    if len(sys.argv) > 1 and not any(name.startswith(k) for k in sys.argv[1:]): continue
    b,st=V._seed(s,BASE); ar=V._arithmetic(st); d=ar.d
    print(name,len(str(ar.x))-1,len(str(d))-1,len(str(b//(ar.x*d)))-1, flush=True)
    pp=set()
    for p,e in st.exact:
        z=(p**(e+1)-1)//(p-1)
        found, unknown = factor(gcd(d,z))
        pp.update(q for q,v in found)
        print(' row',str(p)[:16],e, 'known',found,'unknown_digits',len(str(unknown)),
              'prime',bool(gmpy2.is_prime(unknown)), 'square',bool(gmpy2.is_square(unknown)),flush=True)
    path=w/f'{name}.allow'
    known=set(map(int,path.read_text().split())); known.update(p for p in pp if p>=2**64)
    path.with_suffix('.probe-allow').write_text(''.join(f'{p}\n' for p in sorted(known)),encoding='ascii')
    path=w/f'{name}.hints'; known=set(map(int,path.read_text().split())); known.update(p for p in pp if 75000<p<2**64)
    path.with_suffix('.probe-hints').write_text(''.join(f'{p}\n' for p in sorted(known)),encoding='ascii')
