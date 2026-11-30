"""Generate the (11,48) certificate packet and verify every closed cell with the frozen core.

  certs/cell48_{f}_{h}.json  -- closed second-layer cells (forest data + dual floors)
  certs/aux48_{f}.json       -- two-row graft used for the auxiliary h-branch bound
  certs/ecpp48.json          -- ECPP chains used by the cell/aux forests
  certs/fibers48.json        -- exact child domains for f=12,16 and covered h sets
Generation runs in this process (2 workers); Verify11.py is the acceptance entry.
"""
import sys, json, gzip, time
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
import Cell48
from Cell48 import C, T, B, K

REM = {12: [2,4,6,8,10,12,14,16,18,20,22,24,26,28,30],
       16: [2,4,6,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42,46]}
CERT = H / 'certs'
SLIM = H.parents[1] / 'UnifiedEvening2400/B/Slim'
CELL_TASKS = []


def slim_book():
    book = {}
    for p in sorted(SLIM.glob('F*.json.gz')):
        d = json.load(gzip.open(p))
        for k, v in d.get('ecpp', {}).items():
            book.setdefault(str(k), v)
    return book


def big_pool_book():
    d = json.loads(gzip.decompress((H / 'pool11.json.gz').read_bytes()))
    return dict(d['ecpp'])


def closed_record(f, h):
    wp = H / 'Work' / f'bigpool_{f}_{h}.json'
    if wp.exists():
        d = json.loads(wp.read_bytes())
        return d['roots'], [(int(q), int(z)) for q, z in d['owners']], int(d.get('head', 96)), 'bigpool'
    for path, src in ((H / 'growth48d.json', 'growth4'), (H / 'growth48c.json', 'growth3'),
                      (H / 'growth48b.json', 'growth2'), (H / 'growth48.json', 'growth1')):
        if path.exists():
            d = json.loads(path.read_bytes())
            k = f'{f}:{h}'
            if k in d and d[k].get('closed'):
                return d[k]['roots'], [(int(q), int(z)) for q, z in d[k]['owners']], 96, src
    a = json.loads((H / 'assess48d.json').read_bytes())
    k = f'{f}:{h}'
    if k in a and a[k].get('closed'):
        s, roots, edges, head = Cell48.graft([(11, 48), (T, f), (K[f], h)], head=96)
        return roots, edges, head, 'slim-graft'
    return None


def aux_cert(f):
    s, roots, edges, head = Cell48.graft([(11, 48), (T, f)], head=96)
    return dict(first=f, pivot=K[f], roots=roots, owners=[[q, z] for q, z in edges], head=head)


def work_cell(item):
    sys.set_int_max_str_digits(0)
    sys.path.insert(0, str(H))
    import Verify11 as V
    f, h = item
    cert = json.loads((CERT / f'cell48_{f}_{h}.json').read_bytes())
    V.ECPP.update(json.loads((CERT / 'ecpp48.json').read_bytes()))
    rows = [(11, 48), (T, f), (K[f], h)]
    s = V.State(rows)
    if s.conflict:
        return f, h, None, None, 'conflict'
    edges = [(int(q), int(z)) for q, z in cert['owners']]
    try:
        V.validate_forest(s, cert['roots'], edges, cert['head'], V.prime_any)
        a = V.Forest(s, cert['roots'], edges, cert['head']).lower()[0]
        b = V.exact_leaf(rows, cert['roots'], edges, cert['head'])
    except Exception as e:
        return f, h, None, None, f'{type(e).__name__}: {e}'
    return f, h, V.floor10(a), V.floor10(b), None


def main():
    sys.set_int_max_str_digits(0)
    import multiprocessing as mp
    t0 = time.time()
    cells = []
    for f in (12, 16):
        for h in REM[f]:
            rec = closed_record(f, h)
            if rec:
                cells.append((f, h, rec))
    print('closed cells to certify', len(cells), flush=True)
    used = set()
    for f, h, (roots, owners, head, src) in cells:
        used |= {q for q in roots if q >= 2 ** 64}
        used |= {q for pr in owners for q in pr if q >= 2 ** 64}
    tb = slim_book() | big_pool_book()
    ecpp = {str(q): tb[str(q)] for q in sorted(used)}
    print('ecpp chains', len(ecpp), 'used big nodes', len(used), flush=True)
    (CERT / 'ecpp48.json').write_text(json.dumps(ecpp, separators=(',', ':')) + '\n')
    for f, h, (roots, owners, head, src) in cells:
        rec = dict(key=[11, 48], first=f, h=h, pivot=K[f], roots=roots,
                   owners=[[int(q), int(z)] for q, z in owners], head=head, source=src, floor=None)
        (CERT / f'cell48_{f}_{h}.json').write_text(json.dumps(rec, separators=(',', ':')) + '\n')
    for f in (12, 16):
        a = aux_cert(f)
        (CERT / f'aux48_{f}.json').write_text(json.dumps(a, separators=(',', ':')) + '\n')
        print('AUX', f, 'roots', len(a['roots']), 'edges', len(a['owners']), flush=True)
    # parallel dual-recurrence verification and floor recording
    out = {}
    with mp.Pool(2) as pl:
        for f, h, fa, fb, err in pl.imap_unordered(work_cell, [(f, h) for f, h, _ in cells]):
            k = f'{f}:{h}'
            if err:
                print('FAIL', k, err, flush=True)
                raise SystemExit(1)
            out[k] = min(fa, fb)
            print('CERT', k, 'floors', fa, fb, 'sec', round(time.time() - t0, 1), flush=True)
    for f, h, _ in cells:
        p = CERT / f'cell48_{f}_{h}.json'
        rec = json.loads(p.read_bytes())
        rec['floor'] = out[f'{f}:{h}']
        p.write_text(json.dumps(rec, separators=(',', ':')) + '\n')
    # fiber schedule: exact child domains and covered h sets
    sys.path.insert(0, str(H.parents[2] / 'Research/AstraFinalAfternoon2400/Seven'))
    from VerifyForest import child_domain
    fib = {}
    for f in (12, 16):
        dom, tail = child_domain([(11, 48), (T, f)], (19, 7), K[f])
        dom = sorted(int(x) for x in dom)
        closed = sorted(h for h in dom if f'{f}:{h}' in out)
        aux = [h for h in dom if h not in closed]
        fib[str(f)] = dict(pivot=K[f], domain=dom, tail=tail, closed=closed, aux=aux)
        print('FIBER', f, 'domain', len(dom), 'closed', len(closed), 'aux', len(aux),
              'residual', [h for h in dom if h not in closed], flush=True)
    (CERT / 'fibers48.json').write_text(json.dumps(fib, indent=1, sort_keys=True) + '\n')
    (H / 'certs48_gen.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
    print('DONE certs', len(out), 'sec', round(time.time() - t0, 1), flush=True)


if __name__ == '__main__':
    main()
