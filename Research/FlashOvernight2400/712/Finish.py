"""Assemble the final deliverables: Residual2.json, Rows.json, Summary.json, Proof.md, Progress.md.

Run after certification:  python -I -S -B -X int_max_str_digits=0 Finish.py
It re-runs Verify712.py --write first (subprocess), then rewrites the reports.
"""
import sys, json, subprocess, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
NB = R / 'DualKeyBreakthrough2400/A/Next712'
B = 10 ** 2400

T0 = time.time()


def run_verify():
    p = subprocess.run([sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0',
                        str(HERE / 'Verify712.py'), '--write'],
                       capture_output=True, text=True, cwd=str(R.parent))
    print(p.stdout[-2000:])
    if p.returncode != 0:
        print(p.stderr[-2000:])
        raise SystemExit('VERIFY712 FAILED')
    return p.stdout


def certs():
    out = []
    for p in sorted((HERE / 'certs').glob('accepted_*.json')):
        d = json.loads(p.read_bytes())
        out.append((p, d))
    return out


def summary(verify_stdout):
    old = json.loads((NB / 'Residual.json').read_bytes())
    new = json.loads((HERE / 'Residual2.json').read_bytes())
    cl = certs()
    closed_cells = [[d['tag'], d.get('h')] for _, d in cl]
    per_parent = {}
    for tag, v in new['closed'].items():
        per_parent[tag] = dict(closed=v, domino=1 if old['remaining'][tag] is None else len(old['remaining'][tag]['exponents']))
    dom_total = sum(1 if v is None else len(v['exponents']) for v in old['remaining'].values())
    out = dict(
        status=new['status'],
        key='(7,12)',
        frozen_baseline='4793cb5a3b215cb25e11f051a7e8c4a1281b7575',
        origin_parent_prefixes=old['origin'],
        new_certificates=len(cl),
        closed_exact_cells=closed_cells,
        per_parent=per_parent,
        parent_rows_total=len(old['remaining']),
        parent_rows_fully_closed=new['parent_closed'],
        parent_rows_remaining=new['parent_remaining'],
        cells_total_in_residual_domain=dom_total,
        cells_still_remaining=dom_total - new['net_new_exact_cells'],
        residual_domain=new['remaining'],
        verify_command='python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/712/Verify712.py',
        verify_output_last_line=verify_stdout.strip().splitlines()[-1] if verify_stdout.strip() else '',
        global_ledger_touched=False,
        notes=('Only exact prefixes are excluded; no global shard ledger change (status NON_CLOSED). '
               'All bounds are exact integers from the frozen Nov25/Compose kernel; every named prime is '
               '<2^64 deterministic or replayed ECPP.'),
    )
    (HERE / 'Summary.json').write_text(json.dumps(out, indent=1) + '\n')
    return out


def obstacle_rows(s):
    """Per-parent obstacle geometry: remaining cells, best remaining gap, largest certified root of D."""
    import K712
    cells = K712.space()
    res = K712.residual()
    ck = K712.prime_checker()
    from Growth import discover_roots
    lg = B.bit_length()
    rows = []
    for tag, v in res.items():
        rem = s['residual_domain'].get(tag)
        if rem is None:
            continue
        exps = [h for h in (rem['exponents'] if rem else [])]
        if not exps:
            continue
        P = cells[tag]
        st = K712.state(P)
        roots = discover_roots(st.D, set(st.rows) | set(st.bad))
        maxroot = max((q.bit_length() for q in roots), default=0)
        gaps = []
        for h in exps:
            sc = K712.state(P + [(v['pivot'], h)])
            gaps.append(lg - sc.base.bit_length())
        rows.append(dict(tag=tag, rem=len(exps), min_gap=min(gaps), D_bits=st.D.bit_length(),
                         roots=len(roots), max_root_bits=maxroot))
    return rows


def proof(s, verify_stdout):
    old = json.loads((NB / 'Residual.json').read_bytes())
    cl = certs()
    L = []
    A = L.append
    A('# (7,12) 精确键：新增精确排除证书与压缩余域')
    A('')
    A('冻结基线 `4793cb5a`，分支 `research/flash-overnight-2400`。本文只交付**精确前缀排除**与更新后的精确余域；')
    A('不修改全局账本，不声称整键闭合。状态：`%s`。' % s['status'])
    A('')
    A('## 1. 设置与规范')
    A('')
    A('- 设 `N` 为奇完全数，`19∤N`，`v_7(N)=12`，`N≤10^2400`。`Q=16148168401=σ(7^12)`，')
    A('  `f=v_Q(N)∈{12,42}`。`f=12` 时 `T=σ(Q^12)/13`，`v_T=2`，`L=3453283`（冻结 `Domain.py`）。')
    A('- 冻结 `Residual.json` 的 514 个真实父前缀中余 59 个；本包逐**精确子前缀**（父前缀 + 真实枢轴指数）排除，')
    A('  每个证书自带完整前缀、强制根、所有者边、head 与素数证书。')
    A('- 全部尺寸比较为严格整数不等式 `LB > 10^2400`；全部具名素数 `<2^64` 确定性判定或 ECPP 链由')
    A('  `PrimeCheck.level` 逐层复验到 64 位（冻结 `Recheck`）。')
    A('')
    A('## 2. 方法（精确核）')
    A('')
    A('固定精确前缀 `P`，`X=∏p^e`，`S=oddpart(σ(X))`，`D=nonsupport(S,X)`，`base=X·D`。')
    A('把 `D` 的**真实**素因子作根（根必须整除 `D`，由核重算），按单父所有者森林递推：')
    A('对节点 `z` 与真实可行指数 `f`（偶指数或唯一 Euler 槽 `f≡1 mod 4`）计')
    A('`z^f · nonsupport(σ(z^f), pool) · ∏child`，对全部 `f` 与 Euler 位置取最小值；')
    A('该值严格是 `N` 的下界（冻结 `Nov25/Compose/Forest`，接受阶段用同一核重放）。')
    A('')
    A('发现侧新增：从当前最小见证路径的真实 `σ` 余块中**精确**提取素因子（试除、Pollard/ECM、或对 probable prime')
    A('用仓库 `EcppGen` 生成 ECPP 链），作为新所有者边；只有能提高下界的边被保留（证书只含最终边集）。')
    A('新增素因子若 `<2^64` 直接确定性使用；否则随证书附 ECPP 链。')
    A('')
    A('## 3. 新增排除的精确子前缀')
    A('')
    A('| 父前缀 tag | 枢轴指数 h | 下界十进制位数 | 根/边 | 新增 ECPP |')
    A('|---|---:|---:|---:|---:|')
    for p, d in cl:
        A('| `%s` | %s | %d | %d/%d | %d |' % (d['tag'], d.get('h'), d['bound_digits'],
                                              len(d['roots']), len(d['owners']), len(d['ecpp'])))
    A('')
    A('共 **%d 个精确子前缀**被完整排除（每个都覆盖该前缀下所有可能的支持结构，无遗漏）。' % len(cl))
    A('')
    A('## 4. 逐父余域（精确）')
    A('')
    A('| 父 tag | 域大小 | 已闭子值 | 剩余子值 |')
    A('|---|---:|---|---|')
    for tag, v in old['remaining'].items():
        if v is None:
            state = 'CLOSED' if tag not in s['residual_domain'] else 'OPEN (需整行证书)'
            A('| `%s` | 1 | %s | %s |' % (tag, 'ROW' if state == 'CLOSED' else '', state))
            continue
        pp = s['per_parent'].get(tag, dict(closed=[]))
        rem = s['residual_domain'].get(tag)
        A('| `%s` | %d | %s | %s |' % (tag, len(v['exponents']), pp['closed'],
                                       'ALL-CLOSED' if rem is None else str(rem['exponents'])))
    A('')
    A('## 5. 复验')
    A('')
    A('```')
    A('python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/712/Verify712.py')
    A('```')
    A('该入口：逐证书用冻结 `Compose.validate_forest`+`Forest.lower` 重算下界并断言严格 `>10^2400`；')
    A('用 `Residual.json` 重建 514 父域并断言每个被闭子值在旧余域内、无重复；再逐字段比对 `Residual2.json`。')
    A('最近一次输出：`%s`。' % (verify_stdout.strip().splitlines()[-1] if verify_stdout.strip() else ''))
    A('')
    A('## 6. 障碍（未闭部分）')
    A('')
    A('- 大多数剩余格的 `D` 主要由未分解匿名块构成：`σ(T²)/(3L)` 约 236 位十进制（784 bit）、')
    A('  `σ(Q^42)/(43·173)` 约 425 位十进制（1412 bit）；`Discover` 只能对可达 `σ` 余块用 ECM 找中小因子。')
    A('- 深格（base 与 `10^2400` 差 >2100 bit）的已知根只有 3、13 等小素数，增长级联不足以补足尺寸差。')
    A('- `Compose.Forest.lower` 对加边并非单调（Euler 折扣的存在使部分加边降低下界）；本包只保留经过')
    A('  最终核复算仍 `>B` 的边集，不依赖单调性。')
    A('')
    A('逐父几何（剩余子值、最小缺口 bit、`D` 位长、`D` 的已认证根个数与最大根位长）：')
    A('')
    A('| 父 tag | 余子值 | 最小缺口(bit) | D bits | D 根数 | 最大根 bits |')
    A('|---|---:|---:|---:|---:|---:|')
    try:
        for r in obstacle_rows(s):
            A('| `%s` | %d | %d | %d | %d | %d |' % (r['tag'], r['rem'], r['min_gap'],
                                                     r['D_bits'], r['roots'], r['max_root_bits']))
    except Exception as ex:  # obstacle table is informative only
        A('| (generation issue: %s) |' % type(ex).__name__)
    A('')
    A('## 7. 文件')
    A('')
    A('- `certs/accepted_*.json`：每个已闭精确前缀的完整机器可读证书（前缀、根、边、head、ECPP）。')
    A('- `Residual2.json`：冻结 59 父域的精确更新（逐子值集合差，无重叠）。')
    A('- `Rows.json`：59 父 → 已闭/剩余子值清单与父状态。')
    A('- `Summary.json`：机器可读汇总。')
    A('- 发现侧脚本（非接受核，可复跑）：`K712.py`、`Growth.py`、`Ecpp.py`、`BatchRun.py`、`Certify.py`。')
    (HERE / 'Proof.md').write_text('\n'.join(L) + '\n', encoding='utf8')
    return len(L)


def progress(s):
    L = []
    A = L.append
    A('# Progress · FlashOvernight2400/712 ((7,12) 精确键)')
    A('')
    A('- 状态：`%s`；`(7,12)` 未整键闭合，未改全局账本。' % s['status'])
    A('- 冻结基线 `4793cb5a` / 分支 `research/flash-overnight-2400`；只写本目录。')
    A('- 出发：冻结 `Residual.json` 59 父（12,2 组 7、42,2 组 29、42,6 组 3、42,10 组 20）。')
    A('- 交付：**%d** 个精确子前缀新排除（每个覆盖该精确前缀全部结构）；%d 个父仍开放。' %
      (s['new_certificates'], s['parent_rows_remaining']))
    for tag, v in s['per_parent'].items():
        A('  - `%s`: 已闭 %s / 域 %d' % (tag, v['closed'], v['domino']))
    A('- 余域：`Residual2.json`（%d 父、%d 子值剩余）；`Rows.json` 为逐父清单。' %
      (s['parent_rows_remaining'], s['cells_still_remaining']))
    A('- 验证：`python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/712/Verify712.py`')
    A('- 最近验证输出：`%s`。' % s['verify_output_last_line'])
    A('- 障碍：匿名块 `σ(T²)/(3L)`（784 bit）、`σ(Q^42)/(43·173)`（1412 bit）未分解；深格已知根过小；')
    A('  `Compose.Forest.lower` 对加边非单调（Euler 折扣），证书只保留复算后仍 >B 的最终边集。')
    A('- 下一步：优先 (12,2,66 剩 h=2)、(12,2,78 剩 4,10) 与 42,2,0 缺3支 21 值的新根/新前缀结构；')
    A('  对 3 小时量级，可继续增长-认证流水线（每批跑完立即 `Verify712.py --write`）。')
    (HERE / 'Progress.md').write_text('\n'.join(L) + '\n', encoding='utf8')


if __name__ == '__main__':
    assert __debug__
    t = time.time()
    stdout = run_verify()
    s = summary(stdout)
    n = proof(s, stdout)
    progress(s)
    import subprocess as _sp
    _sp.run([sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0', str(HERE / 'RowsTracker.py')],
            check=True)
    print('FINISH OK certs', s['new_certificates'], 'parents_remaining', s['parent_rows_remaining'],
          'cells_remaining', s['cells_still_remaining'], 'proof lines', n, 'elapsed', round(time.time() - T0, 1))
