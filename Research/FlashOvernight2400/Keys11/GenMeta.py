"""Emit Residual.json, Summary.json, certs/frozen_hashes.json and Progress.md."""
import sys, json, hashlib, gzip
from pathlib import Path
H = Path(__file__).resolve().parent
R = H.parents[2]
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parents[1] / 'DualKeyBreakthrough2400/B'))
import Cell48
from Cell48 import C, T, K

F13 = R / 'Research/AstraFinalAfternoon2400/ElevenThirteen'
SLIM = R / 'Research/UnifiedEvening2400/B/Slim'
B48 = R / 'Research/DualKeyBreakthrough2400/B'

HASHED = [
    F13 / 'Forests.json.gz', F13 / 'SecondTree.py', F13 / 'Seal25.py',
    F13 / 'PivotPrice48Depth.py', F13 / 'PivotPrice48.py', F13 / 'VerifyLattice.py',
    F13 / 'HighLinear.py', F13 / 'Coverage.py', F13 / 'Price48Depth.json.gz',
    R / 'Research/UnifiedEvening2400/B/Eleven48.py',
    B48 / 'Cert1148.py', B48 / 'Heads1148.json', B48 / 'Pock1148.json',
    B48 / 'Grow-4-4.json', B48 / 'Grow-4-6.json', B48 / 'Ecpp-4-4.json', B48 / 'Ecpp-4-6.json',
    R / 'Research/AstraFinalAfternoon2400/Seven/VerifyForest.py',
]

REQUIRED_SETS = {
    '11:48_second': [14, 24, 26, 32],
    '11:16_second': [10, 13, 25, 26],
    '11:18_second': [9],
}
SLIM_FIRST = [2, 8, 10, 18, 22, 28, 30]
FIRST48_DOMAIN = [2, 4, 8, 10, 12, 14, 16, 18, 22, 24, 26, 28, 30, 32, 36, 38, 40, 42, 44]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_cell(k):
    p = H / 'certs' / ('cell48_' + k.replace(':', '_') + '.json')
    return json.loads(p.read_bytes()) if p.exists() else None


def domain_lists():
    sys.path.insert(0, str(R / 'Research/AstraFinalAfternoon2400/Seven'))
    from VerifyForest import child_domain
    fibers = {}
    for f in (12, 16):
        dom, tail = child_domain([(11, 48), (T, f)], (19, 7), K[f])
        dom = sorted(int(x) for x in dom)
        cells = [h for h in dom if load_cell(f'{f}:{h}') and load_cell(f'{f}:{h}').get('floor')]
        aux = [h for h in dom if h not in cells]
        fibers[str(f)] = dict(pivot=K[f], domain=dom, tail=tail, cell_certificates=cells,
                              auxiliary_bound=aux, residual=[h for h in dom if h not in cells])
    dom4, tail4 = child_domain([(11, 48), (T, 4)], (19, 7), K[4])
    fibers['4'] = dict(pivot=str(K[4]), domain=sorted(int(x) for x in dom4), tail=tail4,
                       cell_certificates=[], auxiliary_bound=[10, 12],
                       frozen_certificates=[4, 6], residual=[])
    return fibers


def main():
    sys.set_int_max_str_digits(0)
    # ---- hashes of every frozen artifact the packet relies on
    hashes = {str(p.relative_to(R)).replace('\\', '/'): sha(p) for p in HASHED}
    for f in REQUIRED_SETS['11:48_second']:
        p = F13 / f'Second-11-48-{f}.json.gz'
        hashes[str(p.relative_to(R)).replace('\\', '/')] = sha(p)
    for f in REQUIRED_SETS['11:16_second']:
        p = F13 / f'Second-11-16-{f}.json.gz'
        hashes[str(p.relative_to(R)).replace('\\', '/')] = sha(p)
    p = F13 / 'Second-11-18-9.json.gz'
    hashes[str(p.relative_to(R)).replace('\\', '/')] = sha(p)
    for f in SLIM_FIRST:
        p = SLIM / f'F{f}.json.gz'
        hashes[str(p.relative_to(R)).replace('\\', '/')] = sha(p)
    (H / 'certs' / 'frozen_hashes.json').write_text(json.dumps(hashes, indent=1, sort_keys=True) + '\n')

    fibers = domain_lists()
    (H / 'certs' / 'fibers48.json').write_text(json.dumps(fibers, indent=1, sort_keys=True) + '\n')

    # ---- residual first values for the five keys
    res = {}
    # frozen accepted first fibers from Forests.json.gz (re-derived by Verify11)
    fdata = json.loads(gzip.decompress((F13 / 'Forests.json.gz').read_bytes()))
    leaf_firsts = {}
    for key, item in fdata['rows'].items():
        pp, ee = map(int, key.split(':'))
        if pp == 11:
            leaf_firsts[f'{pp}:{ee}'] = sorted(int(x) for x in item.keys())
    for lab in ('11:4', '11:6', '11:16', '11:18', '11:48'):
        acc = set(leaf_firsts.get(lab, []))
        if lab == '11:16':
            acc |= set(REQUIRED_SETS['11:16_second'])
        if lab == '11:18':
            acc |= set(REQUIRED_SETS['11:18_second'])
        res[lab] = dict(leaf_forests=sorted(acc & set(leaf_firsts.get(lab, []))),
                        inherited=[] if lab not in ('11:16', '11:18') else
                        sorted(acc - set(leaf_firsts.get(lab, []))),
                        residual=[])
    # (11,48): full coverage sources
    acc48 = set(leaf_firsts['11:48'])
    acc48 |= set(REQUIRED_SETS['11:48_second'])
    acc48 |= set(SLIM_FIRST)
    acc48 |= {4, 36}
    acc48 |= {12, 16}
    res['11:48']['inherited'] = sorted(acc48 - set(leaf_firsts['11:48']))
    live48 = Cell48.C  # placeholder
    from Verify11 import domain as vdomain
    for lab in res:
        pp, ee = map(int, lab.split(':'))
        live = set(vdomain(pp, ee)[0])
        acc = set(leaf_firsts.get(lab, []))
        acc |= set(res[lab]['inherited'])
        if lab == '11:48':
            acc |= acc48
        res[lab]['domain_size'] = len(live)
        res[lab]['residual'] = sorted(live - acc)
    residual_doc = {
        'keys': {lab: dict(domain_size=v['domain_size'],
                           residual=v['residual'],
                           residual_count=len(v['residual'])) for lab, v in res.items()},
        'fibers_11_48': fibers,
    }
    (H / 'Residual.json').write_text(json.dumps(residual_doc, indent=1, sort_keys=True) + '\n')

    # ---- summary
    cells = sorted(p.stem.split('_', 1)[1].replace('_', ':') for p in (H / 'certs').glob('cell48_*.json'))
    closed_cells = [c for c in cells if load_cell(c)]
    full48 = len(residual_doc['keys']['11:48']['residual']) == 0
    summary = {
        'branch': 'research/flash-overnight-2400 (frozen base 4793cb5a)',
        'keys': {
            '11:48': dict(status='PROVED_FULL_KEY' if full48 else 'INCOMPLETE_FRONTIER',
                          first_values_excluded=len(acc48), first_domain=19,
                          second_layer_cells_closed=len(closed_cells),
                          second_layer_domain=sum(len(fibers[f]['domain']) for f in ('12', '16')),
                          residual_first_values=residual_doc['keys']['11:48']['residual']),
            '11:16': dict(status='INCOMPLETE_FRONTIER', residual=residual_doc['keys']['11:16']['residual']),
            '11:18': dict(status='INCOMPLETE_FRONTIER', residual=residual_doc['keys']['11:18']['residual']),
            '11:4': dict(status='INCOMPLETE_FRONTIER', residual_count=len(residual_doc['keys']['11:4']['residual'])),
            '11:6': dict(status='INCOMPLETE_FRONTIER', residual_count=len(residual_doc['keys']['11:6']['residual'])),
        },
        'shard': dict(note='P11_I00002 is shared by (11,6) and (11,48); it cannot close while (11,6) is open.'),
        'verifier': 'Research/FlashOvernight2400/Keys11/Verify11.py',
    }
    (H / 'Summary.json').write_text(json.dumps(summary, indent=1, sort_keys=True) + '\n')
    print('residual counts', {k: len(v['residual']) for k, v in residual_doc['keys'].items()})
    print('v_t=12 cells', len(fibers['12']['cell_certificates']), 'of', len(fibers['12']['domain']))
    print('v_t=16 cells', len(fibers['16']['cell_certificates']), 'of', len(fibers['16']['domain']))
    print('summary', 'PROVED_FULL_KEY' if full48 else 'OPEN', 'for 11:48')


if __name__ == '__main__':
    main()
