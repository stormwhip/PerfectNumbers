"""Run discovery growth on one exact cell (tag,h) or parent row (h=-)."""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Growth import *


def run(tag, h=None, head=96, ecpp_limit=0, steps=30, bad=(), save=None, verbose=True):
    cells = space()
    P = cells[tag]
    if h is not None:
        v = residual()[tag]
        assert v is not None and h in v['exponents']
        P = P + [(v['pivot'], h)]
    lb, ff, added, certs, hist, roots, leftovers = grow(tag + ('' if h is None else f'|{h}'), P, bad=bad, head=head,
                                      steps=steps, ecpp_limit=ecpp_limit, verbose=verbose, save=save)
    out = dict(tag=tag, h=h, head=head, bad=list(bad), added=[[int(q), int(z)] for q, z in added],
               ecpp=certs, digits=digits(lb), win=lb > B, hist=hist, roots=roots,
               leftovers=[[int(z), int(f), int(C)] for (z, f, C) in leftovers])
    if save:
        Path(save).write_text(json.dumps(out, separators=(',', ':')))
    return out


if __name__ == '__main__':
    assert __debug__
    tag = sys.argv[1]
    h = None if sys.argv[2] == '-' else int(sys.argv[2])
    head = int(sys.argv[3]) if len(sys.argv) > 3 else 96
    lim = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    steps = int(sys.argv[5]) if len(sys.argv) > 5 else 30
    save = HERE / 'certs' / ('grow_%s_%s.json' % (tag.replace(',', '-'), h))
    out = run(tag, h, head, lim, steps, save=str(save))
    print('RESULT', out['tag'], out['h'], 'digits', out['digits'], 'win', out['win'],
          'new', len(out['added']), 'certs', len(out['ecpp']), flush=True)
