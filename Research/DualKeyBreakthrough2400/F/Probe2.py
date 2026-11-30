"""Probe 2: head sensitivity of Compose.Forest on open (19,46) q^6 cells."""
import sys, time
from pathlib import Path
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'Conserved2400' / 'C' / 'Phase2'))
import Other46 as O

if __name__ == '__main__':
    cells = [tuple(map(int, s.split(','))) for s in sys.argv[1:]]
    for cell in cells:
        for head in (32, 64, 128, 256):
            t = time.time()
            r = O.ordinary(*cell, head=head)
            print(cell, 'head', head, r, round(time.time() - t, 2), flush=True)
