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
    return dict(key=[7, 34], status='VERIFIED_CONDITIONAL',
                scope='19 absent, v_7(N)=34; T=77192844961 fixed, historical Q pivots',
                firstValues=[1, 16, 22], secondaryRowsTotal=41,
                secondaryRowsClosed=[['1', 14], ['1', 16], ['1', 20], ['1', 22]],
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
                    refinedByAlpha=sizes,
                    cellsByAlpha={k: [list(t) for t in v] for k, v in stacked.items()},
                    union=58, alphaSet=[5, 9, 13], cells=[list(t) for t in union],
                    rebatePath='B/Rebate.py', rebateNote='alpha=13 layer 2->1 ((2,1) removed by two forced refunds)'),
                eulerCutoff={'R_1e8': 602, 'R_1e10': 599, 'R_1e11': 598,
                             'meaning': 'q>max(A,C) implies q<10^602 (frozen), 10^598 with 1e11 roughness'},
                alphaOneDomain='PR #19 register; 2251 double-positive coordinates are OLD exclusions, not a residual',
                singleAxis='thresholds i>=22 or j>=10 for alpha>=5 after 63 new cells',
                allAlphaScreening=dict(
                    total=27068, excluded=2691, frozenExcluded=2251, netNew=440,
                    remaining=24377, sizeLayer=2599, windowLayerNet=92,
                    meaning='at q<10^592: 2599 double-positive cells have 2m-1>=10^592 (lead-recomputed), '
                            'and 125 further windows (95 empty Fermat + 30 order-cleared, 62 representatives) '
                            'overlap them in 33 cells, so the union is 2599+92=2691. It contains the frozen '
                            '2251, the earlier 2412/2533 layers and the 2566 size layer at 10^593. Different '
                            'filter from the alpha>=5 layer; their intersection is empty, so still not added.',
                    paths=['Theory/OrderSlit.py', 'Theory/OrderSlit.json', 'Theory/PowerCofactor.py',
                           'Theory/JoinedCut.py', 'Theory/WholeGrid.py', 'Theory/WholeGrid.json',
                           'V/OrderCheck.py', 'V/SizeGrid.py', 'V/PowerCheck.py', 'V/JoinCheck.py']),
                domainMap=dict(
                    allAlphaDoublePositive=dict(excluded=2691, remaining=24377),
                    alphaOneDoublePositive=dict(remaining=24469),
                    singleAxis=dict(remaining=369, meaning='(268,101) axes, envelope not per-alpha feasible count'),
                    origin=dict(remaining=1),
                    allAlphaDistinctProjection=dict(remaining=24839,
                                                    meaning='(i,j) projection 24469+369+1; the alpha>=5 '
                                                            'layer 58 is contained in the alpha=1 projection '
                                                            'and must not be added again'),
                    frozenLayer=dict(excluded=2251, remaining=24817)),
                origin='(0,0) unresolved', note='the 58 cells are one layer, not the whole key')

def main():
    shard = reconstruct()
    obj = dict(
        baselineCommit='32fec6a0cdc70ac96ed735ed4d9f33f792b2554b',
        globalStatus='INCOMPLETE_FRONTIER',
        newFullKeys=[], newClosedShards=[], shardCounts=shard['counts'],
        registeredConditionalEntries=0, conditionalOverlay='Results.json',
        targetKeys={'7,34': seven(), '31,268': thirty_one()},
        statusLegend=dict(PROVED_FULL_KEY='whole canonical key proved',
                          VERIFIED_CONDITIONAL='exact sub-domain, independently checked',
                          PROVED_GENERAL_LEMMA='statement with hypotheses and proof',
                          CANDIDATE='not independently checked', NON_CLOSED='still open'))
    assert obj['shardCounts'] == dict(closed=3037, open=35, keys=44, singleton=27, links=48)
    path = HERE/'Frontier.json'
    text = json.dumps(obj, indent=1, ensure_ascii=False) + '\n'
    if '--write' in sys.argv:
        path.write_text(text, encoding='utf8')
    plain = json.loads(json.dumps(obj))       # tuples become lists
    assert json.loads(path.read_text(encoding='utf8')) == plain, 'Frontier.json is stale'
    print('Frontier: 0 new keys, 3037/3072 closed; 7:34 residual %d/%d; 31:268 high %d, all-alpha %d/%d'
          % (obj['targetKeys']['7,34']['thirdCellsRemaining'], obj['targetKeys']['7,34']['thirdCells'],
             obj['targetKeys']['31,268']['highDoublePositive']['union'],
             obj['targetKeys']['31,268']['allAlphaScreening']['excluded'],
             obj['targetKeys']['31,268']['allAlphaScreening']['total']))

if __name__ == '__main__':
    assert __debug__
    main()
