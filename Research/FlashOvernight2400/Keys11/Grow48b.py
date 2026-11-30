"""Second-generation growth: resume + periodic full donor-node harvest (discovery only)."""
import sys, json, gzip, time
from pathlib import Path
from functools import cache
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import Cell48
from Cell48 import C, T, B, K
from Grow48 import bigpool, pack_ecpp_keys, factor_any, divides_sigma, grows
sys.path.insert(0, str(H.parents[1] / 'AstraFinalAfternoon2400/Overnight31Two'))
from FastForest import FastForest
SLIM = H.parents[1] / 'UnifiedEvening2400/B/Slim'

_deep = None


def donor_nodes():
    global _deep
    if _deep is not None:
        return _deep
    adj, ecpp = bigpool()
    nodes = set(adj)
    for qs in adj.values():
        nodes.update(qs)
    for p in sorted(SLIM.glob('F*.json.gz')):
        d = json.load(gzip.open(p))
        nodes.update(int(x) for x in d.get('roots', ()))
        for q, z in d['edges']:
            nodes.add(int(q))
            nodes.add(int(z))
    _deep = sorted(nodes - {2})
    return _deep


def grows2(f, h, start=None, max_rounds=40, head=96, deep_every=8):
    t0 = time.time()
    P = [(11, 48), (T, f), (K[f], h)]
    if start is not None:
        d = json.loads(Path(start).read_bytes())
        s = C.State(P)
        roots = [int(x) for x in d['roots']]
        owners = [(int(q), int(z)) for q, z in d['owners']]
        head = int(d.get('head', head))
    else:
        s, roots, owners, head = Cell48.graft(P, head=head)
    ff = FastForest(s, roots, owners, head, record=True)
    v, mark = ff.lower()
    print('START2', f, h, 'floor', len(str(v)) - 1, 'gap', 2400 - len(str(v)) + 1,
          'edges', len(owners), 'resume', bool(start), flush=True)
    adj_big, ecpp_big = bigpool()
    pkeys = pack_ecpp_keys()
    deep = donor_nodes()
    print('  donor nodes', len(deep), flush=True)
    added = []
    workp = H / 'Work' / f'grow_{f}_{h}.json'
    for rnd in range(max_rounds):
        if v > B:
            workp.write_text(json.dumps({'f': f, 'h': h, 'floor': len(str(v)) - 1, 'roots': roots,
                                         'owners': [[q, z] for q, z in ff.owners.items()],
                                         'head': head}, separators=(',', ':')) + '\n')
            print('CLOSED2', f, h, 'floor', len(str(v)) - 1, 'rounds', rnd,
                  'sec', round(time.time() - t0, 1), flush=True)
            return v, roots, list(ff.owners.items()), added, True
        wit = list(ff.witness(mark))
        cand = {}
        do_deep = (rnd % deep_every == 0)
        for z, fe, Cv in wit:
            S = C.sig_odd(z, fe)
            if Cv > 1:
                for q in factor_any(Cv, True):
                    if q in ff.V or q in s.rows or q in s.bad or s.D % q == 0:
                        continue
                    if not (q < 2 ** 64 and C.pc.prime64(q)):
                        continue
                    if S % q == 0:
                        cand.setdefault(q, z)
            if z in adj_big:
                for q in adj_big[z]:
                    if q in ff.V or q in s.rows or q in s.bad or s.D % q == 0:
                        continue
                    if q >= 2 ** 64 and str(q) not in ecpp_big and str(q) not in pkeys:
                        continue
                    if q < 2 ** 64 and not C.pc.prime64(q):
                        continue
                    if divides_sigma(q, z, fe):
                        cand.setdefault(q, z)
            if do_deep:
                for q in deep:
                    if q in ff.V or q in s.rows or q in s.bad or s.D % q == 0:
                        continue
                    if q.bit_length() > S.bit_length():
                        continue
                    if q >= 2 ** 64 and str(q) not in ecpp_big and str(q) not in pkeys:
                        continue
                    if q < 2 ** 64 and not C.pc.prime64(q):
                        continue
                    if divides_sigma(q, z, fe):
                        cand.setdefault(q, z)
        new = [(q, z) for q, z in cand.items() if q not in ff.V]
        for q, z in new:
            ff.add_owner(q, z)
        added += new
        v, mark = ff.lower()
        workp.write_text(json.dumps({'f': f, 'h': h, 'floor': len(str(v)) - 1, 'roots': roots,
                                     'owners': [[q, z] for q, z in ff.owners.items()],
                                     'head': head}, separators=(',', ':')) + '\n')
        print('  ROUND2', rnd, 'floor', len(str(v)) - 1, 'cand', len(cand), 'added', len(new),
              'deep', do_deep, 'sec', round(time.time() - t0, 1), flush=True)
        if not new and not do_deep:
            print('STUCK2', f, h, 'floor', len(str(v)) - 1, flush=True)
            return v, roots, list(ff.owners.items()), added, False
    print('END2', f, h, 'floor', len(str(v)) - 1, 'closed', v > B, flush=True)
    return v, roots, list(ff.owners.items()), added, v > B


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    a = sys.argv[1:]
    f, h = int(a[0]), int(a[1])
    start = H / 'Work' / f'grow_{f}_{h}.json'
    mr = int(a[2]) if len(a) > 2 else 40
    head = int(a[3]) if len(a) > 3 else 96
    grows2(f, h, start if start.exists() else None, max_rounds=mr, head=head)
