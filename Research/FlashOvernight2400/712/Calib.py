"""Calibrate the union forest on known-excluded (7,12) rows, then measure the 59 remaining."""
import sys, time, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from K712 import *

def show(tag, cells=None, head=128, bad=()):
    cells = cells or space()
    pk = cells[tag]
    t0 = time.time()
    lb, info = forest(pk, bad=bad, head=head)
    dt = time.time() - t0
    print(f'{tag:12s} head={head} roots={info["roots"]:4d} edges={info["edges"]:5d} '
          f'floor={info["floor"]:5d} B? {lb > B} n={info["n"]} {dt:.1f}s', flush=True)
    return lb, info

if __name__ == '__main__':
    assert __debug__
    cells = space()
    known = ['12,2,20', '12,2,100', '12,2,106', '12,2,18', '42,2,22', '42,10,106', '42,2,4']
    for tag in known:
        if tag in cells:
            show(tag, cells)
