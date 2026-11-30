"""Grow all remaining (11,48) residual cells in parallel; write per-cell certs for closed ones."""
import sys, json, gzip, time
from pathlib import Path
H = Path(__file__).resolve().parent
REM = {12: [2,4,6,8,10,12,14,16,18,20,22,24,26,28,30],
       16: [2,4,6,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42,46]}
CERT = H / 'certs'


def ecpp_books():
    d = json.loads(gzip.decompress((H / 'pool11.json.gz').read_bytes()))
    book = dict(d['ecpp'])
    SLIM = H.parents[1] / 'UnifiedEvening2400/B/Slim'
    for p in sorted(SLIM.glob('F*.json.gz')):
        x = json.load(gzip.open(p))
        for k, v in x.get('ecpp', {}).items():
            book.setdefault(str(k), v)
    return book


def work(item):
    sys.set_int_max_str_digits(0)
    sys.path.insert(0, str(H))
    import Grow48
    f, h = item
    try:
        v, roots, edges, added, closed = Grow48.grows(f, h, max_rounds=25, head=96,
                                                     use_big=True, factor_res=True, use_net=True)
        nodes = set(roots) | {q for q, z in edges} | {z for q, z in edges}
        big = [q for q in nodes if q >= 2 ** 64]
        return dict(f=f, h=h, floor=len(str(v)) - 1, closed=closed, roots=roots,
                    owners=[[q, z] for q, z in edges], added=len(added),
                    big=[q for q in big], err=None)
    except Exception as e:
        import traceback
        return dict(f=f, h=h, floor=None, closed=False, err=f'{type(e).__name__}: {e}',
                    trace=traceback.format_exc()[-800:])


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    import multiprocessing as mp
    only = sys.argv[1:]
    if only:
        items = [(int(x.split(':')[0]), int(x.split(':')[1])) for x in only]
    else:
        # recompute the open set from the latest slim-pool assessment
        src = H / 'assess48d.json'
        d = json.loads(src.read_bytes())
        items = [(int(k.split(':')[0]), int(k.split(':')[1]))
                 for k, v in sorted(d.items()) if not v['closed']]
    print('items', items, flush=True)
    book = ecpp_books()
    out = {}
    with mp.Pool(6) as pl:
        for r in pl.imap_unordered(work, items):
            key = f"{r['f']}:{r['h']}"
            out[key] = r
            (H / 'growth48.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
            print('DONE', key, 'floor', r['floor'], 'CLOSED' if r['closed'] else ('ERR ' + str(r['err'])), flush=True)
            if r['closed']:
                rec = dict(key=[11, 48], first=r['f'], pivot=None, roots=r['roots'],
                           owners=r['owners'], head=96, floor=r['floor'], added=r['added'])
                # attach ECPP chains for every node >= 2**64 used by the forest
                nodes = set(r['roots']) | {q for q, z in r['owners']} | {z for q, z in r['owners']}
                cert = {}
                missing = []
                for q in sorted(nodes):
                    if q < 2 ** 64:
                        continue
                    if str(q) in book:
                        cert[str(q)] = book[str(q)]
                    else:
                        missing.append(q)
                rec['ecpp'] = cert
                rec['missing_ecpp'] = missing
                (CERT / f'cell48_{r["f"]}_{r["h"]}.json').write_text(
                    json.dumps(rec, separators=(',', ':')) + '\n')
    ncl = sum(1 for r in out.values() if r['closed'])
    print('SUMMARY closed', ncl, 'of', len(out), flush=True)
