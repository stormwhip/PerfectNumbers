"""Batch growth over the ranked 319 exact cells; certify any win immediately."""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Growth import *
from Rank import cells as all_cells
from Certify import certify

B = 10 ** 2400


def ranked_cells():
    lg = B.bit_length()
    out = []
    for tag, h, P in all_cells():
        s = state(P)
        out.append((lg - s.base.bit_length(), tag, h, P))
    out.sort()
    return out


def run_shard(k, n, head=128, lim=140, steps=50, out=None, max_gap=10 ** 9, min_gap=0):
    rc = [r for r in ranked_cells() if min_gap <= r[0] <= max_gap]
    mine = rc[k::n]
    Path(out).write_text('')
    f = open(out, 'a')
    print('shard', k, 'of', n, 'cells', len(mine), 'of filtered', len(rc), flush=True)
    for gap, tag, h, P in mine:
        t0 = time.time()
        save = HERE / 'certs' / ('grow_%s_%s.json' % (tag.replace(',', '-'), h))
        try:
            lb, ff, added, certs, hist, roots, leftovers = grow(
                f'{tag}|{h}', P, head=head, steps=steps, ecpp_limit=lim, verbose=False, save=str(save))
            # grow() saves the label form; rewrite with the frozen parent tag for certification
            if save.exists():
                rec_s = json.loads(save.read_bytes())
                if rec_s.get('tag') != tag:
                    rec_s['tag'] = tag
                    rec_s['h'] = h
                    save.write_text(json.dumps(rec_s, separators=(',', ':')))
            rec = dict(tag=tag, h=h, gap0=gap, digits=digits(lb), owners=len(ff.owners),
                       certs=len(certs), win=lb > B, secs=round(time.time() - t0, 1))
            if lb > B:
                try:
                    certify(str(save), use_abs=False)
                    rec['certified'] = True
                except Exception as ex:
                    rec['certified'] = type(ex).__name__ + ':' + str(ex)[:100]
        except Exception as ex:
            rec = dict(tag=tag, h=h, gap0=gap, error=type(ex).__name__ + ':' + str(ex)[:150],
                       secs=round(time.time() - t0, 1))
        f.write(json.dumps(rec) + '\n')
        f.flush()
        print(json.dumps(rec), flush=True)
    f.close()


if __name__ == '__main__':
    assert __debug__
    k, n = int(sys.argv[1]), int(sys.argv[2])
    out = sys.argv[3] if len(sys.argv) > 3 else str(HERE / 'logs' / f'batch_{k}.jsonl')
    max_gap = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9
    head = int(sys.argv[5]) if len(sys.argv) > 5 else 96
    limits = int(sys.argv[6]) if len(sys.argv) > 6 else 140
    min_gap = int(sys.argv[7]) if len(sys.argv) > 7 else 0
    run_shard(k, n, head=head, lim=limits, out=out, max_gap=max_gap, min_gap=min_gap)
