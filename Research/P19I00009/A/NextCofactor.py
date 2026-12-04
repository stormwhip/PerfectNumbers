"""Save the gcd-checked composite tail of an ECM factorization for another search."""
import sys
from pathlib import Path
from math import prod
import gmpy2
from Scope import HERE
W=HERE/'Work'
for name in sys.argv[1:]:
    n=int((W/f'{name}.input').read_text())
    fs=list(map(int,(W/f'{name}.tail1.ecm').read_text().split()))
    assert prod(fs)==n
    big=max(fs)
    if gmpy2.is_prime(big):continue
    (W/f'{name}.next.input').write_text(f'{big}\n',encoding='ascii')
    print(name,len(str(big)),flush=True)
