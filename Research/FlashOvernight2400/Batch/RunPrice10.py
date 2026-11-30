"""Complete the unfinished (19,46) q^10 alpha>=5 weighted-price layer.

Cells: the 1534 still-live (v_A10=f, v_23=h) cells of F/Value10Direct.json with f<=20
(the alpha>=5 local parent domain).  Weight (1,2,1,1); V>10^2400 excludes the cell in
the alpha>=5 stratum only (reviewed TenNext/Proof46 scope), never for alpha=1.
Uses only frozen stdlib modules (Price46 / Weighted).
"""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/FinalNight2400/TenNext'))
sys.path.insert(0, str(REPO / 'Research/FinalNight2400/Ten'))
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
sys.set_int_max_str_digits(0)

Q = 70169234660105574400577005075855017842743056666917902427141
A10 = 4098026841288271
B = 10 ** 2400
OUT = REPO / 'Research/FlashOvernight2400/Batch/certs/price10_cells.json'


def one(cell):
    from Price46 import price
    f, h = cell
    V, Qv, E, XC = price([(19, 46), (Q, 10), (A10, f), (23, h)], [1, 2, 1, 1])
    return (f, h, str(V), len(E), V > B)


def main():
    t0 = time.time()
    src = json.loads((REPO / 'Research/DualKeyBreakthrough2400/F/Value10Direct.json').read_text())
    cells_all = src['cells']
    live = sorted((int(k.split(',')[0]), int(k.split(',')[1]))
                  for k, v in cells_all.items() if v == 'live')
    local = [c for c in live if c[0] <= 20]
    print('live', len(live), 'local f<=20', len(local), flush=True)
    assert len(local) == 1534, len(local)
    ex, res = [], []
    wrk = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    with Pool(wrk) as pool:
        for i, r in enumerate(pool.imap_unordered(one, local, chunksize=8), 1):
            f, h, Vs, ne, over = r
            (ex if over else res).append(dict(f=f, h=h, V_digits=len(Vs) - 1, V=Vs, E=ne))
            if i % 100 == 0:
                print(i, 'done', 'excluded', len(ex), 'remaining', len(res),
                      round(time.time() - t0, 1), 's', flush=True)
    ex.sort(key=lambda x: (x['f'], x['h']))
    res.sort(key=lambda x: (x['f'], x['h']))
    cert = dict(baseline='4793cb5a3b215cb25e11f051a7e8c4a1281b7575',
                key=[19, 46], first_value=10,
                scope='q^10 fibre, alpha>=5 stratum, local parent f<=20 (reviewed price scope)',
                weight=[1, 2, 1, 1],
                cells_total=len(local), excluded=len(ex), remaining=len(res),
                excluded_cells=[[x['f'], x['h']] for x in ex],
                excluded_detail=ex,
                note=('V>10^2400 excludes only Euler exponent alpha>=5; the alpha=1 linear '
                      'stratum is untouched and the counts are not additive with the q^6 layer'),
                command='python Research/FlashOvernight2400/Batch/RunPrice10.py')
    OUT.write_text(json.dumps(cert, indent=1))
    print('DONE excluded', len(ex), 'remaining', len(res), 'seconds', round(time.time() - t0, 1))


if __name__ == '__main__':
    assert __debug__
    main()
