"""List the largest known prime factors (>=10^420) of sigma(19^46 q^6 A6^f D^g) blocks."""
import sys, json
from pathlib import Path
from math import prod
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
C2 = HERE.parents[1] / 'Conserved2400' / 'C' / 'Phase2'
sys.path.insert(0, str(C2))
import Other46 as O
q, g0, D = O.q, O.g0, O.D
HINTS = json.loads((C2 / 'Q46Hints.json').read_bytes())

if __name__ == '__main__':
    seen = set()
    for z, name in ((q, 'q'), (g0, 'A6'), (D, 'D')):
        for d in range(2, 40):
            key = '%d:%d' % (z, d)
            if key not in HINTS:
                continue
            for a, h in HINTS[key]:
                if a.bit_length() >= 1400 and a not in seen:
                    seen.add(a)
                    print(name, 'd', d, 'digits', len(str(a)), 'exp', h,
                          'in_bank', a in set(O.emitgraph(True)[0]) if hasattr(O, 'emitgraph') else '?',
                          flush=True)
    print('total', len(seen))
