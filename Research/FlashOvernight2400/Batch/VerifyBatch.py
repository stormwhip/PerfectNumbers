"""Offline verifier for the FlashOvernight2400/Batch deliverables.

Run (from the repository root, stock CPython, no site packages):
    python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Batch/VerifyBatch.py

Sections
  A  frontier accounting of Research/DualKeyBreakthrough2400/OpenFrontier.json
  B  provenance counts cited by Ranking.md / Ranking.json (read from source JSONs)
  C  (19,46) q^6: 12 newly closed cells, replayed from certs/cert46_q6_closed.json:
     exact state, exact valuation v_r(D) of every new root, primality (deterministic MR
     below 2^64, embedded ECPP rows above), Compose.Forest.lower() > 10^2400, and the
     57 -> 45-cell complement identity.
  D  (19,46) q^10 alpha>=5 weighted-price layer (certs/price10_cells.json): every one of
     the 974 excluded cells is re-priced with the frozen Price46 machine and must satisfy
     V > 10^2400.  This runs in 6 subprocess chunks (the parent keeps -I -S semantics).

Exit code 0 iff every assertion holds; any failure raises (non-zero exit).
"""
import sys, json, subprocess
from pathlib import Path

REPO = Path(r"E:\PerfectNumbers")
BATCH = REPO / 'Research/FlashOvernight2400' / 'Batch'
CERTS = BATCH / 'certs'
QR = (19, 46)
Q_PIVOT = 70169234660105574400577005075855017842743056666917902427141
A6 = 2247860239402417332211
DP = 1252106774386973
B = 10 ** 2400
HEAD = 32
PASS = []


def ok(msg):
    print('PASS:', msg, flush=True)
    PASS.append(msg)


def fail(msg):
    print('FAIL:', msg, flush=True)
    raise SystemExit(1)


def load(rel):
    return json.loads((REPO / rel).read_text(encoding='utf8'))


def prime64(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def load_frozen():
    sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
    sys.path.insert(0, str(REPO / 'Research/NightSevenForest/Release'))
    sys.path.insert(0, str(REPO / 'Research/FinalNight2400/TenNext'))
    sys.path.insert(0, str(REPO / 'Research/FinalNight2400/Ten'))
    sys.set_int_max_str_digits(0)
    import Other46 as O
    import PrimeCheck as pc
    return O, pc


# ------------------------------------------------------------------ A
def section_frontier():
    d = load('Research/DualKeyBreakthrough2400/OpenFrontier.json')
    assert d['TotalShards'] == 3072 and d['ClosedShards'] == 3037, d
    assert d['OpenShards'] == 35 and d['DistinctKeys'] == 43, d
    assert d['SingletonShards'] == 28 and d['Links'] == 46, d
    assert len(d['KeyToShards']) == 43, len(d['KeyToShards'])
    assert len(d['ShardRemainders']) == 35, len(d['ShardRemainders'])
    links = sum(len(v) for v in d['ShardRemainders'].values())
    assert links == 46, links
    single = sum(1 for v in d['ShardRemainders'].values() if len(v) == 1)
    assert single == 28, single
    keys_from_shards = {tuple(k) for v in d['ShardRemainders'].values() for k in v}
    assert len(keys_from_shards) == 43
    per_root = {r: v for r, v in d['ByRoot'].items()}
    assert sum(v['Open'] for v in per_root.values()) == 35
    assert sum(v['Closed'] for v in per_root.values()) == 3037
    ok('frontier 3072=3037+35, 43 keys, 28 singleton shards, 46 links')


# ------------------------------------------------------------------ B
def section_provenance():
    f238 = load('Research/DualKeyBreakthrough2400/F/Forest238.json')
    assert len(f238) == 238
    open_cells = [k for k, v in f238.items() if v[0] == 'open']
    assert len(open_cells) == 57, len(open_cells)
    v10 = load('Research/DualKeyBreakthrough2400/F/Value10Direct.json')['cells']
    live = [k for k, v in v10.items() if v == 'live']
    assert len(live) == 1935, len(live)
    local = [k for k in live if int(k.split(',')[0]) <= 20]
    assert len(local) == 1534, len(local)
    h = load('Research/DualKeyBreakthrough2400/B/Heads1148.json')
    assert len(h['12']['remain']) == 15 and len(h['16']['remain']) == 20
    r36 = load('Research/DualKeyBreakthrough2400/B/36/Residuals.json')
    assert len(r36['150_remaining_ija']) == 804
    assert len(r36['156_remaining_ij']) == 2450
    assert len(r36['256_remaining_ja']) == 1207
    clo = load('Research/DualKeyBreakthrough2400/E/Closure.json')
    open30 = [(f, e) for f, rows in clo.items() for e in rows if not e['closed']]
    assert len(open30) == 210, len(open30)
    best = max(e['bound_bits'] for f, rows in clo.items() for e in rows if not e['closed'])
    assert best == 7972, best
    r31 = load('Research/AstraFinalAfternoon2400/Overnight31Two/ResidualTable.json')
    # 12 residual first fibres; h=192 has no forest row (only root 3, structurally capped)
    assert len(r31) == 11, len(r31)
    assert sorted(int(k) for k in r31) == [4, 6, 130, 150, 172, 178, 222, 240, 250, 280, 282]
    cov = load('Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json')
    raw = {'11:4': 169, '11:6': 77, '11:16': 22, '11:18': 22, '11:48': 15,
           '13:2': 246, '13:4': 94, '13:6': 37, '13:8': 76}
    for k, n in raw.items():
        assert len(cov[k]['remaining']) == n, (k, len(cov[k]['remaining']), n)
        assert cov[k]['min_floor'] >= 2400
    # Ranking uses the newer FinalReceipt.md table for 11/13 first-pivot residuals
    rk = {row['key']: row['residualCount'] for row in
          json.loads((BATCH / 'Ranking.json').read_text())['rows']}
    for k, n in {'11,4': 169, '11,6': 77, '11,16': 18, '11,18': 21,
                 '13,2': 246, '13,4': 94, '13,6': 35, '13,8': 76}.items():
        assert rk[k] == n, (k, rk[k], n)
    assert rk['11,48'] == 35  # 15 + 20 second-level cells (B/Partial1148.md)
    ok('Ranking provenance: 238/57, 1935/1534, 15+20, 804/2450/1207, 210, 7972 bit, 11, '
       '11/13 first-pivot counts (ForestCoverage raw + FinalReceipt newer)')


# ------------------------------------------------------------------ C
def section_q6(O, pc):
    cert = json.loads((CERTS / 'cert46_q6_closed.json').read_text())
    assert cert['key'] == [19, 46] and cert['first_value'] == 6
    assert cert['openCellsBefore'] == 57
    assert cert['closedCount'] == 12 == len(cert['closedCells'])
    assert cert['openCellsAfter'] == 45 == len(cert['openCellsRemaining'])
    vs, ee, ck = O.extras()
    vset = set(vs)
    book = cert['ecpp']

    def prime(n):
        if n < 2 ** 64:
            return prime64(n)
        if str(n) in book:
            cur = n
            for row in book[str(n)]:
                assert row[0] == cur
                cur = pc.level(*row)
            return pc.prime64(cur)
        return ck(n)  # frozen-bank label (existing graph vertex/owner)

    f238 = load('Research/DualKeyBreakthrough2400/F/Forest238.json')
    opens = {tuple(map(int, k.split(','))) for k, v in f238.items() if v[0] == 'open'}
    seen = set()
    for c in cert['closedCells']:
        f, g = c['cell']
        assert (f, g) in opens and (f, g) not in seen, (f, g)
        seen.add((f, g))
        rows = [(19, 46), (Q_PIVOT, 6), (A6, f), (DP, g)]
        st = O.C.State(rows)
        rr, ed = O.graph(st, vs, ee, 1)
        C = O.C
        C.validate_forest(st, rr, ed, HEAD, lambda n: (prime64(n) if n < 2 ** 64 else ck(n)))
        old = C.Forest(st, rr, ed, HEAD).lower()[0]
        assert len(str(old)) - 1 == c['floorBefore'], (f, g, len(str(old)) - 1, c['floorBefore'])
        rrset, own = set(rr), {a for a, b in ed}
        add = []
        for nr in c['newRoots']:
            r = int(nr['r'])
            a, t = 0, st.D
            while t % r == 0:
                t //= r
                a += 1
            assert a == nr['vD'] and a > 0, (f, g, r, a, nr['vD'])
            assert r not in rrset and r not in own, 'new root not new'
            assert r not in vset, 'new root already in frozen bank'
            assert r < 2 ** 64 or str(r) in book, ('new root lacks a prime proof', r)
            assert prime(r), ('primality', r)
            add.append(r)
        rr2 = sorted(rrset | set(add))
        C.validate_forest(st, rr2, ed, HEAD, prime)
        v = C.Forest(st, rr2, ed, HEAD).lower()[0]
        assert len(str(v)) - 1 == c['floorAfter'], (f, g, len(str(v)) - 1, c['floorAfter'])
        assert v > B, ('cell not closed', f, g)
    assert len(seen) == 12
    rem = {tuple(x) for x in cert['openCellsRemaining']}
    assert len(rem) == 45 and seen.isdisjoint(rem) and (seen | rem) == opens
    ok('(19,46) q^6: 12 cells re-closed from 57 open (57 = 12 closed + 45 remaining; '
       'complement exact, ECPP/MR proofs, forest lower > 10^2400)')


# ------------------------------------------------------------------ D
def section_price_chunk(args):
    cert = json.loads((CERTS / 'price10_cells.json').read_text())
    cells = cert['excluded_detail']
    chunk, total = int(args[0]), int(args[1])
    sys.path.insert(0, str(REPO / 'Research/FinalNight2400/TenNext'))
    sys.path.insert(0, str(REPO / 'Research/FinalNight2400/Ten'))
    sys.set_int_max_str_digits(0)
    from Price46 import price
    n = 0
    for i, c in enumerate(cells):
        if i % total != chunk:
            continue
        V = price([(19, 46), (Q_PIVOT, 10), (4098026841288271, c['f']), (23, c['h'])],
                  [1, 2, 1, 1])[0]
        assert V > B, (c['f'], c['h'])
        assert str(V) == c['V'], ('V mismatch', c['f'], c['h'])
        n += 1
    print(n)


def section_price():
    cert = json.loads((CERTS / 'price10_cells.json').read_text())
    assert cert['cells_total'] == 1534 and cert['remaining'] == 560
    assert cert['excluded'] == 974 == len(cert['excluded_cells'])
    assert cert['weight'] == [1, 2, 1, 1]
    procs = []
    for i in range(6):
        procs.append(subprocess.Popen(
            [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0',
             str(Path(__file__).resolve()), '--price-chunk', str(i), '6'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
    total = 0
    for p in procs:
        out, err = p.communicate()
        if p.returncode != 0:
            fail('price chunk failed: ' + (err or out)[-800:])
        total += int(out.strip().splitlines()[-1])
    assert total == 974, total
    ok('(19,46) q^10 alpha>=5: 974/1534 cells re-priced with V > 10^2400 '
       '(560 remain; alpha=1 stratum untouched)')


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--price-chunk':
        section_price_chunk(sys.argv[2:])
        return
    O, pc = load_frozen()
    print('== A frontier ==')
    section_frontier()
    print('== B ranking provenance ==')
    section_provenance()
    print('== C (19,46) q^6 closed cells ==')
    section_q6(O, pc)
    if '--skip-price' in sys.argv:
        print('\nSECTIONS A-C PASS (%d)  [D skipped by flag]' % len(PASS))
        return
    print('== D (19,46) q^10 alpha>=5 price layer ==')
    section_price()
    print('\nALL SECTIONS PASS (%d)' % len(PASS))


if __name__ == '__main__':
    assert __debug__
    main()
