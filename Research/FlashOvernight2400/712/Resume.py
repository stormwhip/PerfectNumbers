"""Resume a stalled growth state with a larger ECPP/ECM budget, then certify if it wins."""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Growth import *
from Certify import certify


def load_pk(rec):
    tag = rec['tag']
    P = space()[tag]
    h = rec.get('h')
    if h is not None:
        P = P + [(residual()[tag]['pivot'], h)]
    return P


def resume(name, head=None, lim=180, steps=80, out=None):
    rec = json.loads(Path(name).read_bytes())
    tag, h = rec['tag'], rec.get('h')
    P = load_pk(rec)
    owners0 = {int(q): int(z) for q, z in rec['added']}
    head = head or rec['head']
    save = out or str(HERE / 'certs' / ('resume_%s_%s.json' % (tag.replace(',', '-'), h)))
    t0 = time.time()
    lb, ff, added, certs, hist, roots, leftovers = grow(
        f'{tag}|{h}', P, head=head, steps=steps, ecpp_limit=lim, verbose=True,
        save=save, owners0=owners0)
    all_certs = dict(rec.get('ecpp', {}))
    all_certs.update(certs)
    out_rec = dict(tag=tag, h=h, head=head, bad=[], added=[[int(q), int(z)] for q, z in added],
                   ecpp=all_certs, digits=digits(lb), win=lb > B, hist=hist, roots=roots,
                   leftovers=[[int(z), int(f), int(C)] for (z, f, C) in leftovers])
    Path(save).write_text(json.dumps(out_rec, separators=(',', ':')))
    print('RESUME', tag, h, 'digits', digits(lb), 'win', lb > B, 'new', len(added),
          'certs', len(certs), 'secs', round(time.time() - t0, 1), flush=True)
    if lb > B:
        certify(save)
    return lb


if __name__ == '__main__':
    assert __debug__
    name = sys.argv[1]
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else 180
    steps = int(sys.argv[3]) if len(sys.argv) > 3 else 80
    resume(name, lim=lim, steps=steps)
