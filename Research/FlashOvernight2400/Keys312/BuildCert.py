"""Build the Keys312 certificate bundle from the frozen domain and the harvest.

Outputs (all under Research/FlashOvernight2400/Keys312/):
  certs/NewRoots312.json   exact closure certificates (new prime labels only)
  Residual.json            exact residual domain of the 10 open first fibres
  Summary.json             machine-readable result summary

The certificate is written so that Verify312.py (independent, stdlib) redoes every
integer comparison from the frozen prefixes.
"""
import json
import sys
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Verify312 as V

RES = HERE.parents[1]
LIT = RES / 'DualKeyBreakthrough2400' / 'Literature'
OVER = RES / 'AstraFinalAfternoon2400' / 'Overnight31Two'
B = V.B
BAD = V.BAD


def lambdas_of(h):
    """Coupled block-emit weights whose own frozen receipts passed for this first."""
    out = []
    for d, n in ((47, 24), (25, 13)):
        rows = json.loads((LIT / f'Root31Coupled{d}_{n}.json').read_bytes())
        idx = (4, 6, 130, 150, 172, 178, 192, 222, 240, 250, 280, 282).index(h)
        assert rows[idx]['h'] == h
        if rows[idx]['ok']:
            out.append([n, d])
    return out


def roots_of(h):
    d = json.loads((OVER / 'ResidualTable.json').read_bytes())
    if str(h) not in d:
        assert h == 192
        return [3]
    return [int(q) for q in d[str(h)]['roots']]


def harvest():
    """All harvested new prime factors per coordinate."""
    fac = json.loads((HERE / 'Factor312.json').read_bytes())
    out = {}
    for h, rec in fac.items():
        for e, row in rec.items():
            f = {int(q): k for q, k in row['oddfound'].items()}
            if f:
                out[(int(h), int(e))] = f
    for fp in HERE.glob('Find*.json'):
        d = json.loads(fp.read_bytes())
        for key, v in d.items():
            h, e = map(int, key.split(':'))
            m = dict(out.get((h, e), {}))
            m.update({int(q): k for q, k in v['found'].items()})
            out[(h, e)] = m
    return out


def forest_bounds(h, fz_row):
    """Frozen per-coordinate full bounds: third-row arithmetic + the two sealed forest
    recurrences recorded in Root31Packet/Strong (None = closed by that method)."""
    ab = json.loads((LIT / 'Root31Ablate.json').read_bytes())
    local = {int(k): v for k, v in ab[str(h)].items()}
    best = dict(local)
    for name in ('Packet', 'Strong'):
        fp = LIT / f'Root31{name}{h}.json'
        if not fp.exists():
            continue
        s = json.loads(fp.read_bytes())
        for k, v in s['rows'].items():
            k = int(k)
            if v is not None:
                best[k] = max(best.get(k) or 0, v)
    return best


def main():
    fz = json.loads((LIT / 'Root31Frozen.json').read_bytes())
    harv = harvest()
    firsts = {}
    residual = {}
    closures = []
    for h in V.HS:
        k = V.Key(h, roots_of(h), lambdas_of(h))
        dom = k.candidates()
        rec = fz[str(h)]
        closed_frozen = sorted(rec['closed_second'])
        open_ = sorted(rec['remaining_second'])
        bounds = {}
        bounds_frozen = {}
        fb = forest_bounds(h, rec)
        for e, L, D in dom:
            b, H = k.base(e, L, D)
            bounds[str(e)] = V.dg(b)
            bounds_frozen[str(e)] = fb[e]
        floors = [bounds[str(e)] for e in open_]
        floor = min(floors)
        floor_frozen = min(bounds_frozen[str(e)] for e in open_)
        assert floor_frozen == rec['floor'], (h, floor_frozen, rec['floor'])
        assert len(dom) == rec['direct']
        firsts[str(h)] = {'roots': k.roots, 'pivot': k.p, 'Adigits': V.dg(k.A),
                          'Zdigits': V.dg(k.Z), 'Zm4': (k.Z % 4) if k.Z > 1 else 1,
                          'lambdas': [list(x) for x in k.lams],
                          'direct': len(dom), 'closed_frozen': closed_frozen,
                          'open': open_, 'floor_frozen': floor_frozen,
                          'floor_arith': floor, 'bounds_arith': bounds,
                          'bounds_frozen': bounds_frozen}
        # exact residual-domain record
        cells = []
        for e, L, D in dom:
            if e not in open_:
                continue
            y, a_res, known = k.pieces(e, D)
            cells.append({'e': e, 'Ldigits': V.dg(L), 'Ddigits': V.dg(D),
                          'a_res_digits': V.dg(a_res) if a_res > 1 else 0,
                          'base10': bounds[str(e)],
                          'gap_digits': 2400 - bounds[str(e)],
                          'Euler_fixed_at_p': bool(e % 2)})
        residual[str(h)] = {'pivot': k.p, 'roots': k.roots, 'direct': len(dom),
                            'open': open_, 'floor_frozen': floor_frozen,
                            'floor_arith': floor, 'cells': cells}
        # closures
        for e, L, D in dom:
            if e not in open_:
                continue
            y, a_res, known = k.pieces(e, D)
            ext = sorted(r for r in harv.get((h, e), {}) if V.val(D, r) == 1)
            baseb, _ = k.base(e, L, D)
            best = (V.dg(baseb), None)
            for r in ext:
                b, label, P, H = V.closure_bound(k, e, L, D, [r])
                if V.dg(b) >= 2400 and V.dg(b) > best[0]:
                    best = (V.dg(b), {'h': h, 'e': e, 'r': int(r), 'bound10': V.dg(b),
                                      'branch': label})
            if best[1] is not None:
                closures.append(best[1])
    cert = {'key': '(31,2)', 'B_digits': 2400,
            'frozen_domain': {'open_firsts': list(V.HS),
                              'closed_elsewhere': '131 historical fibres + h=172 (2404) + h=280 (2401)'},
            'firsts': firsts,
            'new_closures': closures,
            'n_closed': len(closures)}
    (HERE / 'certs').mkdir(exist_ok=True)
    (HERE / 'certs' / 'NewRoots312.json').write_text(json.dumps(cert, indent=1, sort_keys=True) + '\n',
                                                     encoding='utf8')
    (HERE / 'Residual.json').write_text(json.dumps(residual, indent=1, sort_keys=True) + '\n',
                                        encoding='utf8')
    blocks = HERE / 'certs' / 'Blocks456_466.json'
    summary = {'key': '(31,2)', 'status': 'NON_CLOSED',
               'new_closures': len(closures),
               'open_coordinates_before': sum(len(firsts[str(h)]['open']) for h in V.HS),
               'open_coordinates_after': sum(len(firsts[str(h)]['open']) for h in V.HS) - len(closures),
               'direct_coordinates': sum(firsts[str(h)]['direct'] for h in V.HS),
               'floor_frozen': {str(h): firsts[str(h)]['floor_frozen'] for h in V.HS},
               'floor_arith': {str(h): firsts[str(h)]['floor_arith'] for h in V.HS},
               'closed': [{k: v for k, v in c.items()} for c in closures],
               'shard': 'P31_I00000 unchanged (single open key)',
               'blocks_456_466': json.loads(blocks.read_bytes()) if blocks.exists() else None,
               'verify': 'python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys312/Verify312.py'}
    (HERE / 'Summary.json').write_text(json.dumps(summary, indent=1) + '\n', encoding='utf8')
    print('closures', len(closures), flush=True)
    for c in closures:
        print(c, flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
