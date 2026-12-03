"""Small exact regressions for the f=12 transfer machinery."""
from math import lcm, prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Linear import crt, divisors, part
from Domain import heights, spectrum
from Abundance import guards

assert __debug__
for m in range(1,11):
    for n in range(1,11):
        for a in range(m):
            for b in range(n):
                brute=next((x for x in range(lcm(m,n)) if x%m==a and x%n==b),None)
                assert crt(a,m,b,n)==brute
for r in range(2,10):
    for d in range(1,20):
        parts=[part(r,a) for a in divisors(d)]
        assert prod(parts)==r**d-1
        for q in range(5,200,4):
            if any(q%k==0 for k in range(2,q)) or parts[-1]%q or d%q==0:
                continue
            assert q%lcm(4,d)==1%lcm(4,d)
assert len(heights())==32
assert spectrum(78)['gaps']==[11,77]
assert guards(2)==[5]
assert guards(38)==[5,11,17,23,29]
print('PASS CRT, cyclotomic products/congruence, exact domain and guard regressions')
