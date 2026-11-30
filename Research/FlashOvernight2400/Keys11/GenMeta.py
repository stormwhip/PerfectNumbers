"""Emit Residual.json, Summary.json, certs/frozen_hashes.json and certs/fibers48.json."""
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
CERT = H / 'certs'

HASHED = [
    F13 / 'Forests.json.gz', F13 / 'SecondTree.py', F13 / 'Seal25.py',
    F13 / 'PivotPrice48Depth.py', F13 / 'PivotPrice48.py', F13 / 'VerifyLattice.py',
    F13 / 'HighLinear.py', F13 / 'Coverage.py', F13 / 'Price48Depth.json.gz',
    R / 'Research/UnifiedEvening2400/B/Eleven48.py',
    B48 / 'Cert1148.py', B48 / 'Heads1148.json', B48 / 'Pock1148.json',
    B48 / 'Grow-4-4.json', B48 / 'Grow-4-6.json', B48 / 'Ecpp-4-4.json', B48 / 'Ecpp-4-6.json',
    R / 'Research/AstraFinalAfternoon2400/Seven/VerifyForest.py',
]
SECOND48 = [14, 24, 26, 32]
SECOND16 = [10, 13, 25, 26]
SECOND18 = [9]
SLIM_FIRST = [2, 8, 10, 18, 22, 28, 30]
R4 = K[4]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cell_floor(f, h):
    p = CERT / f'cell48_{f}_{h}.json'
    if not p.exists():
        return None
    return json.loads(p.read_bytes()).get('floor')


def main():
    sys.set_int_max_str_digits(0)
    import Verify11 as V
    # ---- frozen hashes of every artifact relied on
    hashes = {str(p.relative_to(R)).replace('\\', '/'): sha(p) for p in HASHED if p.exists()}
    for f in SECOND48:
        p = F13 / f'Second-11-48-{f}.json.gz'
        hashes[str(p.relative_to(R)).replace('\\', '/')] = sha(p)
    for f in SECOND16:
        p = F13 / f'Second-11-16-{f}.json.gz'
        hashes[str(p.relative_to(R)).replace('\\', '/')] = sha(p)
    p = F13 / 'Second-11-18-9.json.gz'
    hashes[str(p.relative_to(R)).replace('\\', '/')] = sha(p)
    for f in SLIM_FIRST:
        p = SLIM / f'F{f}.json.gz'
        hashes[str(p.relative_to(R)).replace('\\', '/')] = sha(p)
    (CERT / 'frozen_hashes.json').write_text(json.dumps(hashes, indent=1, sort_keys=True) + '\n')
    print('hashes', len(hashes), flush=True)

    # ---- (11,48) fiber coverage (certificate cells + auxiliary bound cells)
    V.load_all_books()
    fibers = {}
    fiber_ok = {}
    for f in (12, 16, 4):
        r = V.R48.get(f, R4)
        dom, tail = V.child_domain([(11, 48), (T, f)], (19, 7), r)
        dom = sorted(int(x) for x in dom)
        cells = [h for h in dom if cell_floor(f, h) is not None]
        frozen = [4, 6] if f == 4 else []
        rest = [h for h in dom if h not in cells and h not in frozen]
        aux = []
        residual = []
        if rest:
            auxdata = V.prepare_aux(f)
            for h in rest:
                b = V.aux_floor(f, h, auxdata)
                need = b > V.B
                (aux if need else residual).append(h)
            v1floor = V.floor10(auxdata['v1'])
        else:
            v1floor = None
        fiber_ok[f] = not residual
        fibers[str(f)] = dict(pivot=str(r), domain=dom, tail=tail,
                              cell_certificates=cells, auxiliary_bound=aux,
                              auxiliary_v1_floor=v1floor,
                              frozen_certificates=frozen,
                              residual_cells=residual, fiber_excluded=fiber_ok[f])
        print('fiber', f, 'domain', len(dom), 'cells', len(cells), 'aux', len(aux),
              'residual', residual, flush=True)
    (CERT / 'fibers48.json').write_text(json.dumps(fibers, indent=1, sort_keys=True) + '\n')

    # ---- residual first values for the five keys
    fdata = json.loads(gzip.decompress((F13 / 'Forests.json.gz').read_bytes()))
    leaf_firsts = {}
    for key, item in fdata['rows'].items():
        pp, ee = map(int, key.split(':'))
        if pp == 11:
            leaf_firsts[f'{pp}:{ee}'] = sorted(int(x) for x in item.keys())
    keysr = {}
    for lab in ('11:4', '11:6', '11:16', '11:18', '11:48'):
        pp, ee = map(int, lab.split(':'))
        live = V.domain(pp, ee)[0]
        acc = set(leaf_firsts.get(lab, []))
        if lab == '11:16':
            acc |= set(SECOND16)
        if lab == '11:18':
            acc |= set(SECOND18)
        if lab == '11:48':
            acc |= set(SECOND48) | set(SLIM_FIRST) | {4, 36}
            for f in (12, 16):
                if fiber_ok[f]:
                    acc.add(f)
        keysr[lab] = dict(domain_size=len(live), accepted=sorted(acc),
                          residual=[f for f in live if f not in acc])
        keysr[lab]['residual_count'] = len(keysr[lab]['residual'])
        print(lab, 'residual', keysr[lab]['residual_count'], flush=True)
    residual_doc = dict(keys=keysr, fibers_11_48=fibers,
                        notes='residual first values; second-layer cells of v_t=12,16 are split in fibers_11_48')
    (H / 'Residual.json').write_text(json.dumps(residual_doc, indent=1, sort_keys=True) + '\n')

    # ---- summary
    full48 = not keysr['11:48']['residual']
    cells_all = [h for f in (12, 16) for h in fibers[str(f)]['domain']
                 if cell_floor(f, h) is not None]
    summary = dict(
        branch='research/flash-overnight-2400 (frozen base 4793cb5a)',
        keys=dict(
            **{'11:48': dict(
                status='PROVED_FULL_KEY' if full48 else 'INCOMPLETE_FRONTIER',
                first_domain=19, first_values_excluded=19 - keysr['11:48']['residual_count'],
                residual_first_values=keysr['11:48']['residual'],
                second_layer=dict(v_t_12=dict(fiber_excluded=fiber_ok[12],
                                              domain=len(fibers['12']['domain']),
                                              residual_cells=fibers['12']['residual_cells']),
                                   v_t_16=dict(fiber_excluded=fiber_ok[16],
                                               domain=len(fibers['16']['domain']),
                                               residual_cells=fibers['16']['residual_cells'])),
                cell_certificates=len(cells_all),
                auxiliary_cells=sum(len(fibers[str(f)]['auxiliary_bound']) for f in (12, 16, 4)),
                note='shard P11_I00002 is shared with (11,6), so a full key gives no closed shard.')},
              **{lab: dict(status='INCOMPLETE_FRONTIER',
                           residual_count=keysr[lab]['residual_count'])
                 for lab in ('11:16', '11:18', '11:4', '11:6')}),
        verifier='Research/FlashOvernight2400/Keys11/Verify11.py (offline stdlib; frozen verifiers as subprocesses)',
        certificates='Research/FlashOvernight2400/Keys11/certs/',
    )
    if not full48:
        summary['keys']['11:48']['status'] = 'INCOMPLETE_FRONTIER'
    (H / 'Summary.json').write_text(json.dumps(summary, indent=1, sort_keys=True) + '\n')
    print('SUMMARY full48', full48, 'residual cells',
          {f: fibers[f]['residual_cells'] for f in ('12', '16')}, flush=True)


if __name__ == '__main__':
    main()
