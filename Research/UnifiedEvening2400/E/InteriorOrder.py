"""Size/primitive-order propagation for A-internal sources in (3,856) E3."""
from math import isqrt
if not __debug__:raise RuntimeError('Run without -O')
X=3**856; B=10**2400; R=100097600002
assert R**92 > isqrt(B*3**7//X) and R**90 <= isqrt(B*3**7//X)
assert next(o for o in range(3,5101,2) if R**(o-1)>isqrt(B*3**7//X))==93
print('A-internal: o<=91; if h+1=o, h<=90; prior prerequisite: all r|A have r>=100097600002')
