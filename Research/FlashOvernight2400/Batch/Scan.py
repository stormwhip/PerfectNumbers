"""Batch ranking scan for the 42 open exact keys (all open keys except (7,12)).

Outputs Research/FlashOvernight2400/Batch/Ranking.json and Ranking.md.
Every residual count / floor value carries its source path.  Bare-prefix bit gaps are
recomputed here with exact integers (L0 = p^e * sigma(p^e) divides N strictly).

Run: python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Batch/Scan.py
"""
import sys, json, math
from pathlib import Path

REPO = Path(r"E:\PerfectNumbers")
B = 10 ** 2400
B_BITS = B.bit_length()          # 7973
LOG2B = 2400 * math.log2(10)     # 7972.627...
HERE = REPO / 'Research/FlashOvernight2400/Batch'
sys.set_int_max_str_digits(0)

ORDER_ROOTS = (19, 7, 11, 31, 13, 3, 5, 17)


def sig(p, e):
    return (p ** (e + 1) - 1) // (p - 1)


def bare_bits(p, e):
    return (p ** e * sig(p, e)).bit_length()


def gap_bits_from_bits(lo_bits):
    return B_BITS - lo_bits


# ---------------------------------------------------------------- documented data
# residual: (count, unit, source, note)
R = {
    (19, 2): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: complete support sieve only; no unified exact residual count'),
    (19, 4): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: A=151*911; complete support sieve'),
    (19, 6): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: A=701*70841; exact valuations not fixed'),
    (19, 8): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: A=3^2*127*523*29989; extra even exponent >=2'),
    (19, 10): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: single cyclotomic block; forced 104281'),
    (19, 12): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: forced 599,29251'),
    (19, 14): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: eight historical supports (all contain 3,31; no 5)'),
    (19, 16): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: single block; whole odd block forced'),
    (19, 18): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: A=Phi_19(19) is prime, forced'),
    (19, 20): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: forced 3 and 701/70841'),
    (19, 30): (210, 'live cells', 'Research/DualKeyBreakthrough2400/E/Report.md', '4 of 214 exact cells closed by square completion; 210 open (each has 3000-3900-bit anonymous U)'),
    (19, 32): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: forced 3,67,127,2113,104281'),
    (19, 46): (45, 'open q^6 cells', 'Research/FlashOvernight2400/Batch/certs/cert46_q6_closed.json',
               'q^6: 12/57 open cells closed by Batch (45 remain); q^10 alpha>=5: 560/1534 remain '
               '(974 newly excluded, cond.); q^12: 222 linear levels; layers not additive'),
    (19, 48): (None, 'supports', 'Research/UnitBalance2400/Inventory.md', 'L: forced 701,70841 plus Phi_49(19)'),
    (7, 4): (225, 'direct second-level live', 'Research/UnifiedEvening2400/B/Report.md', 'direct domain 231, 6 excluded; A=2801 prime'),
    (7, 6): (228, 'direct second-level live', 'Research/UnifiedEvening2400/B/Report.md', 'direct domain 235, 7 excluded; A=29*4733'),
    (7, 10): (None, 'unknown', 'Research/UnitBalance2400/Inventory.md', 'L: A=1123*293459; no residual count registered'),
    (7, 16): (47, 'first-pivot live', 'Research/FinalNight2400/LowSeven/Summary.md', '44 of 91 first values excluded; first strict raw tail 253'),
    (7, 18): (13, 'first-pivot live', 'Research/FinalNight2400/LowSeven/Summary.md', '14 direct-forest firsts left, Gemini 66 excluded; ownership: lead'),
    (7, 24): (40, 'direct second-level live', 'Research/UnifiedEvening2400/B/Report.md', 'direct domain 43, 3 excluded; A=2801*2551*31280679788951'),
    (7, 456): (None, 'anonymous block', 'Research/UnitBalance2400/Inventory.md', 'A: s<=707-style supply constraints only; no exact finite residual'),
    (7, 600): (None, 'anonymous block', 'Research/UnitBalance2400/Inventory.md', 'A: Phi_601(7) single block; no exact residual'),
    (7, 738): (None, 'anonymous block', 'Research/UnitBalance2400/Inventory.md', 'A: linear s<=709; no exact residual'),
    (7, 808): (None, 'anonymous block', 'Research/UnitBalance2400/Inventory.md', 'A: linear s<=707; squarefree side needs >=3 factors'),
    (11, 4): (169, 'first-pivot live', 'Research/AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md', '211 initial, 42 complete fibers'),
    (11, 6): (77, 'first-pivot live', 'Research/AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md', '98 initial, 21 complete fibers'),
    (11, 16): (18, 'first-pivot live', 'Research/AstraFinalAfternoon2400/Audit/OvernightAudit11x16.md', '47 initial, 29 covered (corrected scope), 18 exact residual first exponents'),
    (11, 18): (21, 'first-pivot live', 'Research/AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md', '37 initial, 16 complete fibers'),
    (11, 48): (35, 'second-level cells', 'Research/DualKeyBreakthrough2400/B/Partial1148.md', 'first values left {12,16}: 15 and 20 second values; v_t=4 first fully closed'),
    (13, 2): (246, 'first-pivot live', 'Research/AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md', '297 initial, 51 complete fibers'),
    (13, 4): (94, 'first-pivot live', 'Research/AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md', '122 initial, 28 complete fibers'),
    (13, 6): (35, 'first-pivot live', 'Research/AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md', '50 initial, 15 complete fibers; A=5229043 prime'),
    (13, 8): (76, 'first-pivot live', 'Research/AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md', '89 initial, 13 complete fibers'),
    (13, 612): (None, 'anonymous block', 'Research/UnitBalance2400/Inventory.md', 'A: s<=535; no exact finite residual'),
    (13, 618): (None, 'anonymous block', 'Research/UnitBalance2400/Inventory.md', 'A: s<=532; no exact finite residual'),
    (31, 2): (12, 'first-pivot live', 'Research/AstraFinalAfternoon2400/Overnight31Two/REPORT.md', '143 direct first values; 131 covered; residuals {4,6,130,150,172,178,192,222,240,250,280,282}'),
    (31, 268): (24716, 'projection cells', 'Research/DualKeyBreakthrough2400/Report.md', 'distinct (i,j) projection 24346+369+1; alpha>=5 layer 25 contained, not additive'),
    (31, 456): (None, 'anonymous block', 'Research/UnitBalance2400/Inventory.md', 'A: s<=401, high Euler s<140; no exact finite residual'),
    (31, 466): (None, 'anonymous block', 'Research/UnitBalance2400/Inventory.md', 'A: s<=401, high Euler s<136; no exact finite residual'),
    (3, 6): (4461, 'live cells (3 disjoint branches)', 'Research/DualKeyBreakthrough2400/B/36/Residuals.json', '150_remaining_ija=804, 156_remaining_ij=2450, 256_remaining_ja=1207; not additive across branches'),
    (3, 12): (3, 'branches A/B/C', 'Research/DualKeyBreakthrough2400/G/Full.md', 'A/B/C remain; B branch proved unclosable by size/price route'),
    (3, 856): (1, 'surviving (m,s) cell', 'Research/UnitBalance2400/Inventory.md', 'E3 external alpha=1 multipliers m in {1,5,17}: only (17,827) survives; other species open'),
}

# documented best lower bound of the residual state: (decimal floor digits, source, note)
DOC_FLOOR = {
    (19, 30): (2370, 'Research/DualKeyBreakthrough2400/E/Closure.json', 'placeholder'),
    (19, 46): (2366, 'Research/FlashOvernight2400/Batch/certs/cert46_q6_closed.json',
               'best remaining q^6 cell (28,2) floor 2366 (was 2358); 12 cells closed at 2401-2678'),
    (7, 16): (None, None, None),
    (11, 48): (2022, 'Research/DualKeyBreakthrough2400/B/Heads1148.json', 'first value 16 floor 2022 (first value 12: 1828)'),
    (31, 2): (2334, 'Research/AstraFinalAfternoon2400/Overnight31Two/ResidualTable.json', 'h=172 forest floor 2334; h=280 2128'),
    (3, 12): (1809, 'Research/DualKeyBreakthrough2400/G/Full.md', 'branch B b-free floor 1809 (A 1709, C 1139)'),
    (13, 6): (None, None, None),
    (11, 16): (None, None, None),
}
# keys whose best OPEN residual cell has a measured bit-length lower bound (not a decimal floor)
DOC_GAP_BITS = {
    (19, 30): (1.0, 'Research/DualKeyBreakthrough2400/E/Closure.json',
               'best open cell f=18,h=106: bound_bits=7972 vs B_bits=7973 (1 bit short); '
               'next f=1,h=104 7 bit, f=18,h=101 34 bit'),
}

CLASS = {}
for k, cl in [
    ([(19, 2), (19, 8), (19, 14), (19, 20), (19, 32), (19, 4), (19, 6), (19, 48), (19, 10), (19, 12), (19, 16), (19, 18)], 'L'),
    ([(19, 30), (19, 46)], 'P/J'),
    ([(31, 2)], 'P'),
    ([(31, 268)], 'P/J/A'),
    ([(31, 456), (31, 466)], 'A'),
    ([(7, 4), (7, 6), (7, 10), (7, 24)], 'L'),
    ([(7, 16), (7, 18)], 'P'),
    ([(7, 456), (7, 600), (7, 738), (7, 808)], 'A'),
    ([(11, 4), (11, 6), (11, 16), (11, 18), (11, 48)], 'P'),
    ([(13, 2), (13, 4), (13, 6), (13, 8)], 'P/L'),
    ([(13, 612), (13, 618)], 'A'),
    ([(3, 6), (3, 12)], 'P/A'),
    ([(3, 856)], 'A'),
]:
    for kk in k:
        CLASS[kk] = cl

# reusable assets per key group (paths are evidence entry points)
REUSE = {}
for kk in [(19, 2), (19, 4), (19, 6), (19, 8), (19, 10), (19, 12), (19, 14), (19, 16), (19, 18), (19, 20), (19, 32), (19, 48)]:
    REUSE[kk] = ['Research/Nov25/Compose/Compose.py', 'Research/UnifiedEvening2400/Matrix/EulerOdd/Proof.md',
                 'Research/Night2400/README.md']
for kk in [(7, 4), (7, 6), (7, 24)]:
    REUSE[kk] = ['Research/UnifiedEvening2400/B/Cross.py', 'Research/Nov25/Compose/Compose.py',
                 'Research/DualKeyBreakthrough2400/A/Forest.py (one-owner template)']
for kk in [(7, 16), (7, 18)]:
    REUSE[kk] = ['Research/FinalNight2400/LowSeven/TreeAudit.py', 'Research/Night2400/VerifyFibers.py']
for kk in [(7, 456), (7, 738), (7, 808), (7, 600)]:
    REUSE[kk] = ['Research/Session20261126/Anonymous/AnonymousGuard.md', 'Research/Conserved2400/C/Phase2/EmitGraph.py']
for kk in [(11, 4), (11, 6), (11, 16), (11, 18), (11, 48)]:
    REUSE[kk] = ['Research/AstraFinalAfternoon2400/ElevenThirteen/Forests.json.gz (212 forests)',
                 'Research/AstraFinalAfternoon2400/ElevenThirteen/Coverage.py',
                 'Research/DualKeyBreakthrough2400/B/Heads1148.py (11,48 second pivots)']
for kk in [(13, 2), (13, 4), (13, 6), (13, 8)]:
    REUSE[kk] = ['Research/AstraFinalAfternoon2400/ElevenThirteen/Forests.json.gz', 'Research/UnifiedEvening2400/Lattice/']
for kk in [(13, 612), (13, 618)]:
    REUSE[kk] = ['Research/AstraFinalAfternoon2400/ElevenThirteen/HighLinear.md',
                 'Research/AstraFinalAfternoon2400/ElevenThirteen/ThinGeneral.md']
REUSE[(19, 30)] = ['Research/DualKeyBreakthrough2400/E/Verify.py', 'Research/DualKeyBreakthrough2400/E/Domain.json',
                   'Research/Night2400/Fibers19x30.json.gz']
REUSE[(19, 46)] = ['Research/DualKeyBreakthrough2400/F/Verify.py', 'Research/DualKeyBreakthrough2400/F/Forest238.json',
                   'Research/Conserved2400/C/Phase2/Other46.py', 'Research/AstraFinalAfternoon2400/Overnight31Two/EcppGen.py']
REUSE[(31, 2)] = ['Research/AstraFinalAfternoon2400/Overnight31Two/FastForest.py',
                  'Research/AstraFinalAfternoon2400/Overnight31Two/Grow31.py',
                  'Research/AstraFinalAfternoon2400/Overnight31Two/EcppGen.py',
                  'Research/AstraFinalAfternoon2400/ThirtyOne/ForestVerify.py']
REUSE[(31, 268)] = ['Research/DualKeyBreakthrough2400/V/EulerCheck.py',
                    'Research/DualKeyBreakthrough2400/Headroom.py',
                    'Research/DualKeyBreakthrough2400/Theory/PowerCofactor.py']
REUSE[(31, 456)] = REUSE[(31, 466)] = ['Research/AstraFinalAfternoon2400/ThirtyOne/Proof.md']
REUSE[(3, 6)] = ['Research/DualKeyBreakthrough2400/B/36/Verify.py', 'Research/DualKeyBreakthrough2400/B/36/Residuals.json']
REUSE[(3, 12)] = ['Research/DualKeyBreakthrough2400/G/Verify.py', 'Research/DualKeyBreakthrough2400/G/KernelWheel.py']
REUSE[(3, 856)] = ['Research/AstraFinalAfternoon2400/Audit/Root3Native698Receipt.md',
                   'Research/AstraFinalAfternoon2400/Results.json (dom3 thresholds)']
REUSE.setdefault((7, 10), ['Research/Nov25/Compose/Compose.py', 'Research/Conserved2400/C/Phase2/EmitGraph.py'])
for _kk in list(R):
    REUSE.setdefault(_kk, ['Research/Nov25/Compose/Compose.py', 'Research/DualKeyBreakthrough2400/Theory/Proof.md'])
    CLASS.setdefault(_kk, 'L')


def load(p, gz=False):
    import gzip
    b = (REPO / p).read_bytes()
    return json.loads(gzip.decompress(b) if gz else b)


def main():
    front = load('Research/DualKeyBreakthrough2400/OpenFrontier.json')
    k2s = {tuple(map(int, k.split(','))): v for k, v in front['KeyToShards'].items()}
    s2k = {s: [tuple(x) for x in ks] for s, ks in front['ShardRemainders'].items()}
    # ledger record counts per key (reuse depth)
    led = load('Research/AstraFinalAfternoon2400/Results.json')
    rec = {}
    for e in led['Entries']:
        k = tuple(e['Key'])
        rec[k] = rec.get(k, 0) + 1
    fn = load('Research/FinalNight2400/Results.json')
    rec2 = {}
    for e in fn:
        k = tuple(e['Key'])
        rec2[k] = rec2.get(k, 0) + 1
    # cross-check ForestCoverage counts
    cov = load('Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json')
    for kk, v in cov.items():
        p, e = map(int, kk.split(':'))
        rem = len(v['remaining'])
        if kk in ('11:16', '11:18', '11:4', '11:6', '11:48', '13:2', '13:4', '13:6'):
            doc = R[(p, e)]
            # keep the newer FinalReceipt numbers but record the coverage file count
            R[(p, e)] = doc + (f"ForestCoverage.remaining={rem}",)
    rows = []
    for (p, e), shards in sorted(k2s.items()):
        if (p, e) == (7, 12):
            continue  # owned by seven-twelve
        singleton = len(shards) == 1 and len(s2k[shards[0]]) == 1
        cnt, unit, src, note = R[(p, e)][:4]
        extra = R[(p, e)][4] if len(R[(p, e)]) > 4 else ''
        # bare-prefix bit gap (exact integers)
        bb = bare_bits(p, e)
        # documented floor
        df = DOC_FLOOR.get((p, e), (None, None, None))[0]
        dgb = DOC_GAP_BITS.get((p, e))
        if dgb is not None:
            gapbits = dgb[0]
            gapd = round(gapbits / math.log2(10), 1)
            gsrc = dgb[1]
            df = None
        elif df is None:
            gapd = None
            gapbits = None
            gsrc = 'bare-prefix only (computed here)'
            if cnt:
                gsrc = 'no published residual floor; bare-prefix recomputed'
        else:
            gapd = 2400 - df
            gapbits = round(gapd * math.log2(10), 1)
            gsrc = DOC_FLOOR[(p, e)][1]
        # residual score
        if cnt is None:
            res_score = 0.05
            cnt_disp = 'unbounded/support-only'
        else:
            res_score = 1.0 / (1.0 + math.log10(1 + cnt))
            cnt_disp = cnt
        if gapbits is None:
            gp = gap_bits_from_bits(bb)
            gap_score = 1.0 / (1.0 + gp / 200.0)
            gap_disp = gp
        else:
            gap_score = 1.0 / (1.0 + gapbits / 200.0)
            gap_disp = gapbits
        reuse_n = rec.get((p, e), 0) + rec2.get((p, e), 0)
        reuse_score = min(1.0, reuse_n / 50.0)
        score = 0.40 * (1.0 if singleton else 0.0) + 0.30 * res_score + 0.20 * gap_score + 0.10 * reuse_score
        rows.append(dict(
            key=f'{p},{e}', p=p, e=e, class_=CLASS[(p, e)], shards=shards, singleton=singleton,
            shardGainIfClosed=1 if singleton else 0, coKeys=[f'{a},{b}' for (a, b) in s2k[shards[0]]] if len(shards) == 1 else None,
            residualCount=cnt if cnt is not None else None, residualDisplay=cnt_disp, residualUnit=unit,
            residualSource=src, residualNote=note + ((' ' + extra) if extra else ''),
            documentedFloorDigits=df, gapFromDocumented=gapd, gapBitsDocumented=gapbits,
            gapBitsBarePrefix=gap_bits_from_bits(bb), barePrefixBits=bb,
            gapSource=gsrc, reuseRecords=reuse_n, reuseAssets=REUSE[(p, e)],
            score=round(score, 4), status='OPEN'))
    rows.sort(key=lambda r: -r['score'])
    for i, r in enumerate(rows, 1):
        r['rank'] = i
    out = dict(baseline='4793cb5a3b215cb25e11f051a7e8c4a1281b7575',
               generatedBy='Research/FlashOvernight2400/Batch/Scan.py',
               target='sigma(N)=2N, N odd => N > 10^2400',
               B_bits=B_BITS, note='42 keys = 43 open keys minus (7,12) (owned by seven-twelve). '
               'Residual counts use the key\'s own level/unit; different keys/branches/layers must not be added.',
               shardGainRule='a key closure closes a shard only when it is the last remaining key of that shard',
               rows=rows)
    (HERE / 'Ranking.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))

    # ---- Ranking.md (<= 80 lines)
    L = []
    L.append('# Batch Ranking · 42 open exact keys (baseline 4793cb5a, 2026-11-30)')
    L.append('')
    L.append('目标 `sigma(N)=2N`, N odd ⇒ N>10^2400（B 的 bit 长 = %d）。本表排除 (7,12)（seven-twelve 专攻）。'
             '**计数单位随键不同层/分支，不可跨键或跨层相加**；每条都给出可直接引用的来源路径。' % B_BITS)
    L.append('')
    L.append('排序分 = 0.40·单键片 + 0.30·残域小 + 0.20·bit 缺口小 + 0.10·可复用记录数；b 缺口 = B_BITS − 文献残域代表下界的 bit 长（无文献下界时用本脚本重算的裸前缀 L0=p^e·sigma(p^e)，注明）。')
    L.append('')
    L.append('|#|键|类|单键片/可清片|最新精确残域|文档 floor(10 进位)|缺口(bit)|缺口来源|复用记录|分|')
    L.append('|---:|---|---|---|---:|---:|---:|---|---:|---:|')
    for r in rows:
        if r['residualCount'] is None:
            res = r['residualNote'].split(';')[0] if ';' in r['residualNote'] else r['residualUnit']
            res = res[:46]
        else:
            res = f"{r['residualCount']} {r['residualUnit']}"
        gain = '1' if r['singleton'] else '0(共片)'
        fl = '—' if r['documentedFloorDigits'] is None else str(r['documentedFloorDigits'])
        gp = r['gapBitsDocumented'] if r['gapBitsDocumented'] is not None else r['gapBitsBarePrefix']
        src = r['gapSource'].replace('Research/', '').replace('DualKeyBreakthrough2400', 'DualKey')[:38]
        if 'computed here' in r['gapSource'] or 'bare-prefix' in r['gapSource']:
            src = 'bare-prefix*'
        L.append(f"|{r['rank']}|({r['p']},{r['e']})|{r['class_']}|{gain}|{res}|{fl}|{gp:g}|{src}|{r['reuseRecords']}|{r['score']:.3f}|")
    L.append('')
    L.append('`*` = 无文献残域下界，缺口为裸前缀 p^e·sigma(p^e) 的 bit 差（严格整除，本脚本精确重算）。')
    L.append('')
    L.append('## Top 5（动态排序）')
    L.append('')
    for r in rows[:5]:
        L.append(f"1. **({r['p']},{r['e']})** 分 {r['score']:.3f}；残域 {r['residualDisplay']} {r['residualUnit']}；"
                 f"缺口 {r['gapBitsDocumented'] if r['gapBitsDocumented'] is not None else r['gapBitsBarePrefix']} bit；"
                 f"可清片 {r['shardGainIfClosed']}；来源 `{r['residualSource']}`；复用 `{r['reuseAssets'][0]}`")
    L.append('')
    L.append('## 计数与来源口径')
    L.append('')
    L.append('- 单键片判定与共片键取自 `Research/DualKeyBreakthrough2400/OpenFrontier.json`（3037/3072 闭合、35 开放、43 键、28 单键片、46 关联）。')
    L.append('- 11/13 根首值余量：`Research/AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md` 表；与 `ForestCoverage.json` 的 `remaining` 长度交叉登记。')
    L.append('- (11,48)：`Research/DualKeyBreakthrough2400/B/Partial1148.md` + `B/Heads1148.json`（v_t=12/16 余 15/20 次值）。')
    L.append('- (31,2)：`Research/AstraFinalAfternoon2400/Overnight31Two/ResidualTable.json`（12 首个残纤维；h=172 floor 2334）。')
    L.append('- (19,30)：`Research/DualKeyBreakthrough2400/E/Report.md`（214 精确活格、214−4=210 开放）。')
    L.append('- (19,46)：`Research/DualKeyBreakthrough2400/F/Report.md`（q^6 57/238 无条件余；q^10 1935/3834；q^12 222 层，分首值不可加）。')
    L.append('- (3,6)：`Research/DualKeyBreakthrough2400/B/36/Residuals.json`（804/2450/1207 三支独立，不可相加）。')
    L.append('- (3,12)：`Research/DualKeyBreakthrough2400/G/Full.md`（A/B/C 三支；B 支“尺寸/价格路线原理上不可闭合”）。')
    L.append('- L 类 19/7 低键：`Research/UnitBalance2400/Inventory.md` + `Research/UnifiedEvening2400/Matrix/Keys.md`（支持筛/条件证书，无统一精确余域计数，故计“unbounded/support-only”）。')
    L.append('- 匿名块键（7,456/600/738/808、31,456/466、13,612/618）：只有线性 s 上界与高次 Euler 条件，无有限精确余域。')
    (HERE / 'Ranking.md').write_text('\n'.join(L) + '\n', encoding='utf8')
    print('wrote Ranking.json / Ranking.md;', len(rows), 'keys')
    for r in rows[:8]:
        print(r['rank'], r['key'], r['score'], r['residualCount'], r['residualUnit'],
              r['gapBitsDocumented'], r['gapBitsBarePrefix'])


if __name__ == '__main__':
    assert __debug__
    main()
