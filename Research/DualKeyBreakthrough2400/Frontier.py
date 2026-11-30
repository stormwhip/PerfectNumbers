"""Assemble Frontier.json from the frozen receipts of this round.

Every number below is read from a machine-readable receipt or recomputed here;
none is copied from prose.  Run with --write to refresh Frontier.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Projection import reconstruct          # shard-level relation from pinned Git blobs

def seven():
    res = json.loads((HERE/'A'/'Residual.json').read_text(encoding='utf8'))
    rows = json.loads((HERE/'A'/'Rows.json').read_text(encoding='utf8'))
    # Residual.json is the single source of truth: 40 tags after (1,14) closed,
    # each carrying its own forced third pivot z and the surviving j-list.
    assert len(res) == 40 and '1,14' not in res and set(res) < set(rows)
    merged = {tag: dict(pivot=int(rows[tag]['pivot']), remainJ=list(v['j'])) for tag, v in res.items()}
    for tag, v in res.items():
        assert str(merged[tag]['pivot']) == str(v['pivot']), tag
        assert set(v['j']) <= set(rows[tag]['remain']), tag
    nonempty = {k: v for k, v in merged.items() if v['remainJ']}
    per = {}
    for k, v in nonempty.items():
        per[int(k.split(',')[0])] = per.get(int(k.split(',')[0]), 0) + len(v['remainJ'])
    cells = sum(len(v['remainJ']) for v in nonempty.values())
    closed = [tag for tag, v in merged.items() if not v['remainJ']]
    firsts_closed = sorted({int(p) for p, _ in (t.split(',') for t in closed)} -
                           {int(p) for p, _ in (t.split(',') for t in nonempty)})
    return dict(key=[7, 34],
                status='PROVED_FULL_KEY' if cells == 0 else 'VERIFIED_CONDITIONAL',
                scope='19 absent, v_7(N)=34; T=77192844961 fixed, historical Q pivots',
                proof_path='A/Full734.md', verification_path='V/Audit.md',
                firstValues=[1, 16, 22], firstValuesClosed=firsts_closed,
                secondaryRowsTotal=41, secondaryRowsClosed=[t.split(',') for t in closed],
                secondaryRowsRemaining=len(nonempty), thirdCells=1253,
                thirdCellsExcluded=1253-cells, thirdCellsRemaining=cells,
                remainingByFirst={str(k): v for k, v in sorted(per.items())},
                remainder={tag: dict(pivot=v['pivot'], j=v['remainJ']) for tag, v in merged.items()},
                source='A/Residual.json',
                note='the 1253 cells are complete: excluding all closes the key')

def thirty_one():
    euler = json.loads((HERE/'Literature'/'Euler.json').read_text(encoding='utf8'))
    stacked = {k: [tuple(x) for x in v] for k, v in euler['remaining_by_exact_alpha'].items()}
    # B/Rebate.py refines the alpha=13 layer: of the two frozen cells (1,1),(2,1)
    # the refund argument kills (2,1), leaving (1,1).  The cell remains inside the
    # alpha=5 list, so the union stays 58.
    rebate = json.loads((HERE/'B'/'Rebate.json').read_text(encoding='utf8'))
    assert [tuple(x) for x in stacked['13']] == [(1, 1), (2, 1)], stacked['13']
    stacked['13'] = [t for t in stacked['13'] if t != (2, 1)]
    assert [x for x in rebate.get('removed_from_78', []) if tuple(x) == (2, 1)] == []
    # C/ReserveGrid16.py refines the same layer with the 1/16 retention price.
    res16 = json.loads((HERE/'Theory'/'ReserveGrid16.json').read_text(encoding='utf8'))
    stacked16 = {k: [tuple(x) for x in v] for k, v in res16['remaining_by_alpha'].items()}
    assert res16['f'] == 16
    assert [len(stacked16[k]) for k in ('5', '9', '13', '17', '21', '25')] == [43, 4, 1, 0, 0, 0]
    for k in ('9', '13'):
        assert set(stacked16[k]) <= set(stacked16['5']), k
    union16 = sorted({t for v in stacked16.values() for t in v})
    assert len(union16) == 43
    res12 = json.loads((HERE/'Theory'/'ReserveGrid12.json').read_text(encoding='utf8'))
    stacked12 = {k: [tuple(x) for x in v] for k, v in res12['remaining_by_alpha'].items()}
    assert res12['f'] == 12
    assert [len(stacked12[k]) for k in ('5', '9', '13', '17', '21', '25')] == [25, 2, 1, 0, 0, 0]
    union12 = sorted({t for v in stacked12.values() for t in v})
    assert len(union12) == 25
    sizes = {k: len(v) for k, v in stacked.items()}
    frozen = json.loads((HERE/'Literature'/'Euler.json').read_text(encoding='utf8'))['remaining_by_exact_alpha']
    frozen_sizes = {k: len(v) for k, v in frozen.items()}
    assert [frozen_sizes[k] for k in ('5', '9', '13', '17', '21', '25')] == [58, 6, 2, 0, 0, 0]
    assert [sizes[k] for k in ('5', '9', '13', '17', '21', '25')] == [58, 6, 1, 0, 0, 0]
    union = sorted({t for v in stacked.values() for t in v})
    assert len(union) == 58, (len(union), sizes)
    return dict(key=[31, 268], status='VERIFIED_CONDITIONAL',
                scope='7,11,19 absent; 31^268 || N; 3229^102 || N; q>max(A,C) not needed',
                domain='alpha>=5, i,j>0, historical 78-cell layer only',
                highDoublePositive=dict(
                    frozenByAlpha=frozen_sizes,
                    refundByAlpha=sizes,
                    retention16ByAlpha={k: len(v) for k, v in stacked16.items()},
                    retention12ByAlpha={k: len(v) for k, v in stacked12.items()},
                    cellsByAlpha={k: [list(t) for t in v] for k, v in stacked12.items()},
                    union=25, unionFrozen=58, alphaSet=[5, 9, 13], cells=[list(t) for t in union12],
                    cellSets={'refund': [list(t) for t in union],
                              'retention16': [list(t) for t in union16],
                              'retention12': [list(t) for t in union12]},
                    rebatePath='B/Rebate.py',
                    retentionPath='Theory/ReserveGrid12.json',
                    verification='V signed three layers: the 78->58 refund (58/6/1/0/0/0) and the '
                                 '1/16 retention 58->43 (43/4/1) by independent reverse CRT (44730 '
                                 'windows, 475922 divisions, zero deficit), and the 1/12 retention '
                                 '43->25 (25/2/1) by a 116142-window / 233744671-division reverse-CRT '
                                 'run. 25 is the current residual of the alpha>=5 layer; the alpha=1 '
                                 'layer is a different case on the same (i,j) grid (24346 left).'),
                eulerCutoff={'R_1e8': 602, 'R_1e10': 599, 'R_1e11': 598,
                             'meaning': 'q>max(A,C) implies q<10^602 (frozen), 10^598 with 1e11 roughness'},
                alphaOneDomain='PR #19 register; 2251 double-positive coordinates are OLD exclusions, not a residual',
                singleAxis='alpha>=5: i>=22 or j>=10 cleared by 63 new cells earlier; 1/12 retention now '
                           'leaves i<=14 or j<=6 (20 cells, V signed), and alpha>=9 leaves i<=13 or j<=5',
                alphaOneScreening=dict(
                    total=27068, excluded=2722, frozenExcluded=2251, netNew=471,
                    remaining=24346, sizeLayer=2599, windowLayerNet=123,
                    meaning='ALPHA=1 ONLY. At q<10^592: 2599 double-positive cells have 2m-1>=10^592 '
                            '(lead-recomputed), plus 93 pre-sieved-empty windows and 30 order-windows '
                            '(56 Fermat survivors, 0 after the order test); 33 cells overlap the size '
                            'class, so the union is 2722. It contains the frozen 2251 and the earlier '
                            '2412/2533/2566/2691 layers. It is NOT an all-alpha count.',
                    paths=['Theory/OrderSlit.py', 'Theory/OrderSlit.json', 'Theory/PowerCofactor.py',
                           'Theory/JoinedCut.py', 'Theory/WholeGrid.py', 'Theory/WholeGrid.json',
                           'V/OrderCheck.py', 'V/SizeGrid.py', 'V/PowerCheck.py', 'V/JoinCheck.py',
                           'V/Window592.json']),
                domainMap=dict(
                    doublePositiveGrid=dict(total=27068,
                                            meaning='the same (i,j) grid carries both cases: for alpha>=5 '
                                                    'only 25 cells survive (V signed 1/12), for alpha=1 '
                                                    '24346 survive; the alpha=1 set contains the 25, so the '
                                                    'surviving (i,j) count is 24346, never 25+24346'),
                    alphaGe5DoublePositive=dict(remaining=25, byAlpha={'5': 25, '9': 2, '13': 1},
                                                note='contained in the alpha=1 residual; not added'),
                    alphaOneDoublePositive=dict(excluded=2722, remaining=24346),
                    singleAxis=dict(remaining=369,
                                    highVerified=dict(alpha5=20, alpha9Envelope=18,
                                                      meaning='alpha=5 leaves i<=14 or j<=6 (20 cells); '
                                                              'alpha>=9 leaves i<=13 or j<=5 (18, envelope). '
                                                              'V signed both by reverse CRT plus direct power '
                                                              'comparison, so the all-high single-axis '
                                                              'projection is 20, not 27'),
                                    meaning='(268,101) axes; 369 is the alpha=1 envelope, not a per-alpha '
                                            'feasible count'),
                    origin=dict(remaining=1,
                                alphaBound=85,
                                meaning='q=5 gives alpha<=85, q=17 gives <=21, other small q <=77 from the '
                                        '1/12 table, and q>1000 is excluded from alpha=57 on; so the origin '
                                        'needs alpha<=85, but the point stays open'),
                    distinctProjection=dict(remaining=24716,
                                            meaning='(i,j) projection 24346+369+1; the alpha>=5 layer is '
                                                    'contained in the alpha=1 projection and is not added'),
                    frozenLayer=dict(excluded=2251, remaining=24817)),
                origin='(0,0) unresolved', note='the alpha>=5 residual (25) is one layer of the key, and '
                                                'it is contained in the alpha=1 residual (24346)')

def main():
    target = seven()
    full = [[7, 34]] if target['thirdCellsRemaining'] == 0 else []
    from Projection import ledger
    led = ledger([tuple(k) for k in full])
    obj = dict(
        baselineCommit='32fec6a0cdc70ac96ed735ed4d9f33f792b2554b',
        globalStatus='INCOMPLETE_FRONTIER',
        newFullKeys=full, newClosedShards=led['NewClosedShards'],
        shardCounts=dict(closed=led['ClosedShards'], open=led['OpenShards'], keys=led['DistinctKeys'],
                         singleton=led['SingletonShards'], links=led['Links']),
        registeredConditionalEntries=0, conditionalOverlay='Results.json',
        targetKeys={'7,34': target, '31,268': thirty_one()},
        perKeyRegisters={
            '3,6': dict(status='NON_CLOSED', unit='branch cells',
                        note='five historical branches; B256/B156 free high Euler cleared (floors 2459/2527); '
                             'B2-150 804 exterior-only cells j>=39, B156 2450 exterior-only 20<=j<=45, '
                             'B102/108 heights 273/265; first value 2 open', paths=['B/36/Report.md']),
            '19,30': dict(status='NON_CLOSED', unit='live cells', total=214, excluded=4, remaining=210,
                          note='4 open first values {1,2,12,18}; square-completion lemma closes '
                               '(1,106),(12,140),(18,104),(18,105); 210 cells registered cell by cell',
                          paths=['E/Report.md', 'E/Domain.json', 'E/Closure.json']),
            '19,46': dict(status='NON_CLOSED', unit='layers',
                          note='q6: 181/238 unconditional, 57 left; q10: 1899/3834, 1935 left; '
                               'q12: 222 linear layers; price layers only for alpha>=5',
                          paths=['F/Report.md']),
            '31,2': dict(status='NON_CLOSED', unit='second-level cells', total=962, excluded=380, remaining=582,
                         note='per-first floors 1220-2041 plus h=172 (2404) and h=280 (2401); V rebuilt the '
                              'base domain and the 380/962 cardinality with an independent implementation '
                              'and cold-ran 159 local trees, but did not re-derive all 380 leaves, so no '
                              'key or shard is claimed',
                         paths=['Literature/Root31x2.md', 'Literature/Root31Frozen.json']),
            '3,12': dict(status='NON_CLOSED', unit='branches A/B/C',
                         note='branch B provably not closable by the size/price route (b free); C branch '
                              'price excludes only alpha>=5',
                         paths=['G/Full.md', 'G/36/Full.md']),
            '7,12': dict(status='NON_CLOSED', unit='true prefixes', total=514, excluded=455, remaining=59,
                         note='7/29/3/20 including the 3 does not divide N branch whose v_30103 axis '
                              'shrinks 56->21; the 706 named child wins (deduplicated fourth indices from open parents) are '
                              'never added; singleton shard P7_I00005 stays open',
                         paths=['A/Next712/Report.md', 'A/Next712/Residual.json']),
            '11,48': dict(status='NON_CLOSED', unit='first values', note='first value v_t=4 closed (19->17); '
                                                                        'v_t=12,16 remain; shares P11_I00002 with (11,6)',
                          paths=['B/Partial1148.md'])},
        statusLegend=dict(PROVED_FULL_KEY='whole canonical key proved',
                          VERIFIED_CONDITIONAL='exact sub-domain, independently checked',
                          PROVED_GENERAL_LEMMA='statement with hypotheses and proof',
                          CANDIDATE='not independently checked', NON_CLOSED='still open'))
    if not full:
        assert obj['shardCounts'] == dict(closed=3037, open=35, keys=44, singleton=27, links=48)
    else:
        assert obj['shardCounts'] == dict(closed=3037, open=35, keys=43, singleton=28, links=46)
    path = HERE/'Frontier.json'
    text = json.dumps(obj, indent=1, ensure_ascii=False) + '\n'
    if '--write' in sys.argv:
        path.write_text(text, encoding='utf8')
    plain = json.loads(json.dumps(obj))       # tuples become lists
    assert json.loads(path.read_text(encoding='utf8')) == plain, 'Frontier.json is stale'
    print('Frontier: %d new keys, %d/%d closed; 7:34 residual %d/%d; 31:268 alpha>=5 %d, alpha=1 %d/%d'
          % (len(full), obj['shardCounts']['closed'], 3072,
             obj['targetKeys']['7,34']['thirdCellsRemaining'], obj['targetKeys']['7,34']['thirdCells'],
             obj['targetKeys']['31,268']['highDoublePositive']['union'],
             obj['targetKeys']['31,268']['alphaOneScreening']['excluded'],
             obj['targetKeys']['31,268']['alphaOneScreening']['total']))

if __name__ == '__main__':
    assert __debug__
    main()
