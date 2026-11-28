import json
import runpy
import gzip
from hashlib import sha256
from pathlib import Path

H = Path('.').resolve()
REPO = H.parents[1]
Bm = runpy.run_path('OvernightAudit/audit_11x16_b.py')
St, Fo, exact_leaf, isp, certify = (Bm['St'], Bm['Forest'], Bm['exact_leaf'],
                                    Bm['is_prime64'], Bm['certify_ecpp'])
ECPP = REPO / 'Research' / 'NightOrder' / 'ECPP'


def prime(q):
    if q < 2 ** 64:
        return isp(q)
    p = ECPP / (sha256(str(q).encode()).hexdigest()[:24] + '.json.gz')
    if not p.is_file():
        print('NO FILE', str(q)[:40])
        return False
    ok = certify(q, json.loads(gzip.decompress(p.read_bytes())))
    if not ok:
        print('CERT FAIL', str(q)[:40])
    return ok


P, E, T = 11, 18, 6115909044841454629
splits = json.load(open('Overnight11-18b/split_candidates.json'))
mx = 0
closed = []
for F in splits:
    for sp in splits[F]['splits']:
        z = int(sp['z'])
        for hs, node in sp['children'].items():
            if isinstance(node, str):
                continue
            f = int(hs)
            rows = ((P, E), (T, int(F)), (z, f))
            s = St(rows)
            roots = [int(q) for q in node['roots']]
            owners = [(int(a), int(b)) for a, b in node['owners']]
            head = int(node['head'])
            V = roots + [a for a, _ in owners]
            bad = [(q, prime(q), q in s.rows, q in s.bad) for q in V
                   if not prime(q) or q in s.rows or q in s.bad]
            if bad:
                print('F', F, 'f', f, 'zbits', len(str(z)), 'bad', bad[:4])
                continue
            fl = min(Fo(s, roots, owners, head).lower(),
                     exact_leaf(rows, roots, owners, head))
            fl = len(str(fl)) - 1
            if fl >= 2400:
                closed.append((F, f, fl))
            mx = max(mx, fl)
print('max child floor', mx)
print('top closed', sorted(closed, key=lambda t: -t[2])[:4])
print('closed count', len(closed))
