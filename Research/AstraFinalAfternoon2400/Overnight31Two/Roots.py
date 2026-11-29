"""Discovery-only driver: bank roots for every residual, then best preserved-tree reuse."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, valuation  # noqa: E402
from PivotCheck import C  # noqa: E402

ROOTS = {
    4: [3, 5, 37861, 63601],
    6: [3, 2180921, 604842197],
    130: [3, 263, 5503, 77291],
    150: [3, 20112810879947, 2204509363082628799],
    172: [3, 9343, 25951, 3152071073],
    178: [3, 359, 1797877, 3972766097],
    192: [3],
    222: [3, 80623421],
    240: [3, 30849553487],
    250: [3, 1489938511, 39851392489],
    280: [3, 341895312739, 72048099209171],
    282: [3, 1830611537],
}

if __name__ == '__main__':
    for h, roots in ROOTS.items():
        s = C.State([(31, 2), (331, h)])
        good = []
        for q in roots:
            v = valuation(s.D, q)
            if s.D % q == 0 and q < 2 ** 64:
                good.append((q, v))
        print(h, 'roots', good)
