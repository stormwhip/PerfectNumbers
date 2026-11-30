"""Per-cell composition dump for the 582 open second-level coordinates."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Core312 as K


def dg(n):
    return len(str(n)) - 1


def main(hs):
    fz = K.frozen_remaining()
    for h in hs:
        rem = fz[h]['remaining']
        dom = K.candidates(h)
        rows = []
        for e, L, D in dom:
            if e not in rem:
                continue
            c = K.cell(h, e, D)
            c['L10'] = dg(L)
            rows.append(c)
        rows.sort(key=lambda c: -c['bound10'])
        print(f'h={h} n={len(rows)} min={rows[-1]["bound10"]} max={rows[0]["bound10"]}')
        for c in rows[:8]:
            print('  TOP e=%-4d bound=%-5d L10=%-5d h0=%-3d(digits) em=%-4d emc=%-4d '
                  'ks=%-4d ares=%-4d qex=%d zcase=%s' % (
                      c['e'], c['bound10'], c['L10'], dg(c['h0']), dg(c['em']),
                      dg(c['emc']), dg(c['ks']), dg(c['a_res']), c['qex'], c['zcase']))
        for c in rows[-3:]:
            print('  LOW e=%-4d bound=%-5d L10=%-5d h0=%-3d(digits) em=%-4d emc=%-4d '
                  'ks=%-4d ares=%-4d qex=%d zcase=%s' % (
                      c['e'], c['bound10'], c['L10'], dg(c['h0']), dg(c['em']),
                      dg(c['emc']), dg(c['ks']), dg(c['a_res']), c['qex'], c['zcase']))
        print()


if __name__ == '__main__':
    assert __debug__
    hs = tuple(int(x) for x in sys.argv[1:]) or (192, 282, 150, 6, 130, 250, 178, 240, 222, 4)
    main(hs)
