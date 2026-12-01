"""Pure-integer supplier lower bound for canonical (11,18) at f46."""
from math import prod
T=6115909044841454629
B=10**2400
FACTORS={2:2,3:3,7:1,11:1,19:1,37:1,590077:1,1772893:1}

def divisor_orders(prime):
    assert prime(T) and all(prime(q) for q in FACTORS)
    assert T-1==prod(q**e for q,e in FACTORS.items())
    assert 3**5099>B and (5099+1)//2<T
    ds={1}
    for q,e in FACTORS.items():
        if q%2: ds={d*q**a for d in ds for a in range(e+1)}
    return sorted(o for o in ds if 1<o<=5100)
