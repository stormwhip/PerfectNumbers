"""Emit the unfactored pure Phi_(v137+1)(137) blocks, for ECM only."""
from pathlib import Path
from Scope import HERE, END
from math import gcd
w = HERE / 'Work'
for e in sorted(set(END[16] + END[18])):
    n = (137**(e + 1)-1)//136
    for d in (11, 101, 319411, 8933, 745603139, 2346320474383711003267, 2069, 13913):
        while n % d == 0:
            n //= d
    if n > 1:
        (w / f'Phi137-{e+1}.input').write_text(f'{n}\n', encoding='ascii', newline='\n')
        print(e, len(str(n)), n)
