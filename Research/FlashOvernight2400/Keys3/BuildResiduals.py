"""Rebuild the exact residual domains of the three root-3 keys from frozen certificates.

Only frozen files are read; the frozen price machine Research/AstraFinalAfternoon2400/Three is
imported read-only (stdlib only).  Writes:
    Residual36.json    / certs/Residual36.json
    Residual312.json   / certs/Residual312.json
    Residual3856.json  / certs/Residual3856.json
All counts are exact; different branches / layers are never added together.
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
B = 10 ** 2400
BAN = (7, 11, 13, 19, 31)


def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def floor10(x):
    if isinstance(x, F):
        n, d = x.numerator, x.denominator
    else:
        n, d = x, 1
    k = len(str(abs(n) // d)) - 1
    return -1 if n < d else k


def digits(n):
    return len(str(n))


def root_floor(x, k):
    """exact floor(x**(1/k)) for integer x>=0."""
    if x < 2:
        return x
    lo, hi = 1, 1 << ((x.bit_length() + k - 1) // k)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** k <= x:
            lo = mid
        else:
            hi = mid
    return lo


# ---------------------------------------------------------------- (3,6)
def block36():
    sys.path.insert(0, str(ROOT / 'Research/DualKeyBreakthrough2400/B/36'))
    from Reserve256 import get_context, price2, sig, vp  # frozen, read-only

    out = {'key': [3, 6], 'shard': 'P3_I00005', 'baseline': '4793cb5a',
           'branches': {}, 'residual': {}, 'gaps': {}}
    BR = [
        ('B2-102', ((3, 6), (1093, 2), (398581, 102)), 398581),
        ('B2-108', ((3, 6), (1093, 2), (398581, 108)), 398581),
        ('B2-150', ((3, 6), (1093, 2), (398581, 150)), 398581),
        ('B156', ((3, 6), (1093, 156), (2035349, 46)), 2035349),
        ('B256', ((3, 6), (1093, 256)), 1093),
    ]
    V = {}
    for name, rows, target in BR:
        fx, odd, X, S, D, blocks = get_context(rows)
        p = target
        c = fx[p] - vp(S, p)
        price_val, loss = price2(rows, p)
        V[name] = price_val
        need = {p: c}
        for q in (3, 1093):
            need[q] = fx.get(q, 0) - vp(S, q) if q in fx else 0
        out['branches'][name] = {
            'rows': [[q, h] for q, h in rows],
            'target': target,
            'X_digits': digits(X),
            'D_digits': digits(D),
            'XD_digits': digits(X * D),
            'budget_digits': digits(B // (X * D)),
            'V_floor10': floor10(price_val),
            'V_digits': digits(price_val.numerator // price_val.denominator),
            'demands': {'target_' + str(target): c,
                        '3': fx.get(3, 0) - vp(S, 3) if 3 in fx else 0,
                        '1093': fx.get(1093, 0) - vp(S, 1093) if 1093 in fx else 0},
            'D_non_square': root_floor(D, 2) ** 2 != D,
            'D_coprime_to_X': X % D != 0 and __import__('math').gcd(X, D) == 1,
        }
        del need
    # ---------- alpha = 1 residual cell lists (frozen JSON tables) ----------
    H = ROOT / 'Research/DualKeyBreakthrough2400/B/36'
    tax150 = load(H / 'Local-150-8-45-Tax.json')
    tax256 = load(H / 'Local-256-6-80-Tax.json')
    outer156 = load(H / 'Outer156.json')
    cells150 = [(int(j), int(i), int(a)) for j, rs in tax150.items() for i, a in rs]
    cells256 = [(int(j), int(i), int(a)) for j, rs in tax256.items() for i, a in rs]
    cells156 = [(int(i), int(j)) for i, j in outer156]
    res = load(H / 'Residuals.json')
    assert sorted(cells150) == sorted((int(b), int(a), int(c)) for a, b, c in res['150_remaining_ija'])
    assert sorted((j, a) for j, i, a in cells256) == sorted(
        (int(a), int(b)) for a, b in res['256_remaining_ja'])
    assert all(i == 0 for j, i, a in cells256)
    assert sorted(cells156) == sorted((int(a), int(b)) for a, b in res['156_remaining_ij'])
    out['residual']['B2-150_alpha1_cells'] = {
        'count': len(cells150), 'cell_format': '[j=v_398581(q+1), i=v_1093(q+1), a=v_3(q+1)]',
        'j_range': [min(c[0] for c in cells150), max(c[0] for c in cells150)],
        'depths': len(tax150),
        'per_depth': {str(j): len(rs) for j, rs in sorted(tax150.items(), key=lambda z: int(z[0]))}}
    out['residual']['B256_alpha1_cells'] = {
        'count': len(cells256), 'cell_format': ('[j=v_1093(q+1), a=v_3(q+1)] (the Tax table third '
                                               'coordinate is the constant dummy 0)'),
        'j_range': [min(c[0] for c in cells256), max(c[0] for c in cells256)],
        'depths': len(tax256),
        'per_depth': {str(j): len(rs) for j, rs in sorted(tax256.items(), key=lambda z: int(z[0]))}}
    out['residual']['B156_alpha1_cells'] = {
        'count': len(cells156), 'cell_format': '[i=v_1093(q+1), j=v_2035349(q+1)]',
        'j_range': [min(c[1] for c in cells156), max(c[1] for c in cells156)],
        'i_range': [min(c[0] for c in cells156), max(c[0] for c in cells156)]}
    # ---------- high-Euler residual (alpha >= 5) for 102 / 108 ----------
    for name, h in (('B2-102', 102), ('B2-108', 108)):
        late = load(H / f'LateHeights-{h}.json')
        high = load(H / f'HighTwo-{h}.json')
        pairs = [(int(a), int(q)) for a, qs in late.items() for q in qs]
        out['residual'][f'{name}_alpha_ge5'] = {
            'unbounded_alpha_range': {'min': 5, 'max': high['unbounded_small_exponent_ceiling'],
                                      'step': 4,
                                      'note': 'all odd alpha = 1 mod 4 in [5,225] remain open'},
            'exact_high_alpha_pairs': pairs,
            'exact_high_alpha_pair_count': len(pairs),
            'alpha_upper_bound': max(int(a) for a, q in pairs),
            'Hensel_K': high['Hensel_K']}
    # ---------- quantitative gaps ----------
    K0 = {'B2-102': 150000000001, 'B2-108': 120000000001, 'B2-150': 150000000001}
    p398 = 398581
    for name in ('B2-102', 'B2-108'):
        Vv = V[name]
        br = out['branches'][name]
        D = None
        rows = tuple(tuple(r) for r in br['rows'])
        from Reserve256 import get_context as gc
        fx, odd, X, S, D, blocks = gc(rows)
        VDK = Vv * D * K0[name]
        bmax = -1
        while VDK > B * p398 ** (2 * (bmax + 1)):
            bmax += 1
        forced = bmax + 1
        bound_at_forced = VDK // p398 ** (2 * forced)
        gap = {'V_floor10': floor10(Vv),
               'VDK0_floor10': floor10(VDK),
               'VDK0_digits': floor10(VDK) + 1,
               'b_max_with_VDK0_gt_B_p2b': bmax,
               'b_forced_min': forced,
               'b_free_bound_floor10': floor10(Vv),
               'b_free_gap_digits': 2400 - floor10(Vv),
               'bound_at_forced_b_floor10': floor10(bound_at_forced),
               'gap_at_forced_b_digits': 2400 - floor10(bound_at_forced),
               'bound_at_b0_floor10': floor10(VDK),
               'gap_at_b0_digits': 2400 - floor10(VDK)}
        out['gaps'][name] = gap
    # 150 / 156 / 256: high Euler layer excluded by the frozen tariff a^k D > B^k
    for name, k in (('B2-150', 1), ('B256', 6)):
        from Reserve256 import get_context as gc
        rows = tuple(tuple(r) for r in out['branches'][name]['rows'])
        fx, odd, X, S, D, blocks = gc(rows)
        Vv = V[name]
        num = Vv.numerator ** k * D
        den = Vv.denominator ** k
        bound_int = num // den
        out['gaps'][name] = {'method': 'frozen tariff: V^k * D > B^k (Proof%d)' % (150 if k == 1 else 256),
                             'tariff_k': k,
                             'V_floor10': floor10(Vv),
                             'V^k_D_gt_B^k': num > B ** k * den,
                             'root_floor10': floor10(root_floor(bound_int, k)),
                             'high_euler_layer_excluded': num > B ** k * den}
    # B156 high-Euler layer: frozen High156.py (joint p,t price).  Values replayed 2026-11-30:
    #   Kp,Kt 326438659 3791  (182, 2) (157, 1)  V 3407  global high floor 2527  exceeds? True
    out['gaps']['B156'] = {'method': 'frozen joint high-Euler price (High156.py / Proof156.md)',
                           'V_joint_floor10': 3407,
                           'Kp': 326438659, 'Kt': 3791,
                           't_exponent': 135,
                           'lower_bound_floor10': 2527,
                           'lower_bound_gt_B': True,
                           'high_euler_layer_excluded': True,
                           'replay': 'python -I -S -B -X int_max_str_digits=0 High156.py (exit 0, ~72 s)'}
    out['gaps']['note'] = ('alpha=1 layers are NOT closed for any of the five branches; the '
                           'B2-150/B156/B256 entries only exclude the alpha>=5 layer (b-free '
                           'size/price obstruction remains for alpha=1).')
    open_domain = {
        'B2-102': {
            'alpha_1_cells': {'count': 1224, 'grid': 'i in {0,1}, j in [0,101], a in [0,5]',
                              'status': 'open; no sub-case closed'},
            'alpha_ge_5': {'unbounded_alpha_values': 56, 'alpha_range': [5, 225],
                           'exact_high_alpha_pairs': 13, 'alpha_upper_bound': 265,
                           'status': 'open'},
            'obstruction': 'b free (0<=b<=101); no factorization/kernel bound closes it; '
                           'needs a b upper bound or a new abundance/parity lemma'},
        'B2-108': {
            'alpha_1_cells': {'count': 1296, 'grid': 'i in {0,1}, j in [0,107], a in [0,5]',
                              'status': 'open; no sub-case closed'},
            'alpha_ge_5': {'unbounded_alpha_values': 56, 'alpha_range': [5, 225],
                           'exact_high_alpha_pairs': 6, 'alpha_upper_bound': 253,
                           'status': 'open'},
            'obstruction': 'b free (0<=b<=107); b>=3 forced but b<=107; b-free gap 10^588'},
        'B2-150': {
            'alpha_1_cells': {'count': 804, 'grid': '[j=v_398581(q+1) in 39..106, '
                                                     'i=v_1093(q+1) in {0}, '
                                                     'a=v_3(q+1) in 0..5]',
                              'status': 'open cells; every cell keeps the q|D and '
                                        '(q not| D, emitter base | D) sub-cases open'},
            'alpha_ge_5': {'status': 'EXCLUDED (V floor 2517 > 2400)'},
            'obstruction': 'q|D and internal-emitter sub-cases have no tool; needs factor '
                           'structure of Phi_151(398581) or a new lemma'},
        'B156': {
            'alpha_1_cells': {'count': 2450, 'grid': '[i=v_1093(q+1) in 0..133, '
                                                     'j=v_2035349(q+1) in 20..45]',
                              'status': 'open (all external)'},
            'alpha_ge_5': {'status': 'EXCLUDED (joint high price floor 2527 > 2400)'},
            'obstruction': 'forced 4th ordinary high base z <= 10^8 exists but its exponent is '
                           'free; local tests cannot exclude it (Overnight36 witness family)'},
        'B256': {
            'alpha_1_cells': {'count': 1207, 'grid': '[j=v_1093(q+1) in 23..196, '
                                                     'a=v_3(q+1) in 0..5]',
                              'status': 'open'},
            'alpha_ge_5': {'status': 'EXCLUDED (f=6 tariff V^6 D > B^6, floor 2459)'},
            'obstruction': 'sum-free low-depth sub-cases and the missing Rough256/Inverse256 '
                           'replays; conditional trade bounds only'},
    }
    out['open_domain'] = open_domain
    out['honest_status'] = ('NON_CLOSED for all five branches; no shard is closed. Counts of '
                            'different branches/layers are never added: alpha=1 cells '
                            '(1224/1296/804/2450/1207) and alpha>=5 layers are separate.')
    return out


# ---------------------------------------------------------------- (3,12)
def block312():
    sys.path.insert(0, str(ROOT / 'Research/DualKeyBreakthrough2400/B/36'))
    from Reserve256 import get_context, price2, sig, vp, floor10 as fl10
    out = {'key': [3, 12], 'shard': 'P3_I00007', 'baseline': '4793cb5a', 'branches': {}, 'gaps': {}}
    BR = [
        ('A', ((3, 12), (797161, 1), (398581, 102)), 398581),
        ('B', ((3, 12), (797161, 1), (398581, 108)), 398581),
        ('C', ((3, 12), (797161, 96)), 797161),
    ]
    K0 = {'A': 150000000001, 'B': 120000000001, 'C': 90000000001}
    sizes = {'A': [583, 572], 'B': [617, 605], 'C': [573, 567]}
    for name, rows, target in BR:
        fx, odd, X, S, D, blocks = get_context(rows)
        c = fx[target] - vp(S, target)
        Vv, loss = price2(rows, target)
        out['branches'][name] = {
            'rows': [[q, h] for q, h in rows],
            'target': target,
            'X_digits': digits(X), 'D_digits': digits(D),
            'X_digits_doc': sizes[name][0], 'D_digits_doc': sizes[name][1],
            'demand_target': c,
            'demand_3': fx.get(3, 0) - vp(S, 3) if 3 in fx else 0,
            'V_floor10': floor10(Vv),
            'K0': K0[name],
            'XD_digits': digits(X * D),
            'XDK0_digits': digits(X * D * K0[name]),
        }
        out['branches'][name]['X_digits_match'] = (digits(X) == sizes[name][0])
        out['branches'][name]['D_digits_match'] = (digits(D) == sizes[name][1])
    # A / B b-thresholds
    p = 398581
    for name in ('A', 'B'):
        fx, odd, X, S, D, blocks = get_context(tuple(tuple(r) for r in out['branches'][name]['rows']))
        Vv, _ = price2(tuple(tuple(r) for r in out['branches'][name]['rows']), p)
        VDK = Vv * D * K0[name]
        bmax = -1
        while VDK > B * p ** (2 * (bmax + 1)):
            bmax += 1
        forced = bmax + 1
        bound_at_forced = VDK // p ** (2 * forced)
        out['gaps'][name] = {
            'VDK0_floor10': floor10(VDK),
            'VDK0_digits': floor10(VDK) + 1,
            'b_max_with_VDK0_gt_B_p2b': bmax,
            'b_forced_min': forced,
            'b_free_bound_floor10': floor10(Vv),
            'b_free_gap_digits': 2400 - floor10(Vv),
            'bound_at_forced_b_floor10': floor10(bound_at_forced),
            'gap_at_forced_b_digits': 2400 - floor10(bound_at_forced),
            'closure_blocked_by': 'b free (0 <= b <= demand)',
        }
    # C: unconditional / conditional bounds
    fx, odd, X, S, D, blocks = get_context(tuple(tuple(r) for r in out['branches']['C']['rows']))
    VvC, _ = price2(tuple(tuple(r) for r in out['branches']['C']['rows']), 797161)
    XD = X * D
    XDK = XD * K0['C']
    e2_ub = (2 * 3 ** 12 * 797161 ** 95 * B) // (X * K0['C'])
    e_ub = root_floor(e2_ub, 2)
    # conditional EMIT-SQUARE bounds from G/Full.md section 3.2
    e_ii = root_floor((4 * B) // (5 * XDK), 2)          # e^2 < 5B/(4XDK0) up to factor
    e_ii = root_floor((5 * B) // (4 * XDK), 2)
    e_i = D
    out['gaps']['C'] = {
        'X_square': root_floor(X, 2) ** 2 == X,
        'XD_digits': digits(XD), 'XDK0_digits': digits(XDK),
        'unconditional_e_upper_floor10': floor10(e_ub),
        'unconditional_e_upper_squared_ineq_holds': e_ub ** 2 <= e2_ub < (e_ub + 1) ** 2,
        'conditional_V_floor10': floor10(VvC),
        'conditional_V_gap_digits': 2400 - floor10(VvC),
        'case_e_divides_D_bound_e_floor10': floor10(D),
        'case_emitter_outside_D_e_floor10': floor10(e_ii),
        'closure_blocked_by': ('unfixed alpha=1 Euler row can supply up to 95 units of 797161; '
                               'price machine excludes alpha=1 unfixed Euler emissions, so V_C '
                               'is only conditional; unconditional mass X*D = 10^1139'),
    }
    out['gaps']['A']['note'] = 'A: fixed Euler 797161 (alpha=1); b free (0..101); V*D*K0 only usable at b=0, gap 10^109 there, b-free gap 10^691; no factorization of D closes it'
    out['gaps']['B']['note'] = 'B: fixed Euler 797161 (alpha=1); VDK0 forces b>=3 but b<=107 free; gap at b=3 is 10^9, and the b-free bound is 10^1809 (gap 10^591) -- even a squarefree D does not close it'
    out['gaps']['C']['note'] = 'C: Euler prime unknown; B-free domain; B branch (exponents 108) is NOT closable by size/price (G/Full.md sec.4); A and C remain open'
    out['open_domain'] = {
        'A': {'euler': 'q = 797161 fixed, alpha = 1',
              'shape': 'N = X*D*H, X = 3^12*797161*398581^102, D = Phi_103(398581) = s^2 K, '
                       'H = K w^2 (so N/X is a square)',
              'free_parameter': 'b = number of the 101 units of 398581 supplied by D-support '
                                'rows, 0 <= b <= 101 (free)',
              'known': 'K > 1.5e11; V floor 1709; V D K0 digits 2292 (usable only at b=0); '
                       'b-free gap 10^691',
              'status': 'NON_CLOSED'},
        'B': {'euler': 'q = 797161 fixed, alpha = 1',
              'shape': 'N = X*D*H, X = 3^12*797161*398581^108, D = Phi_109(398581) = s^2 K, '
                       'H = K w^2',
              'free_parameter': 'b in [0,107]; V D K0 > B p^{2b} for b<=2, hence b>=3 forced',
              'known': 'K > 1.2e11; V floor 1809; b-free gap 10^591; even squarefree D only '
                       'forces b>=56 (G/Full.md sec.4)',
              'status': 'NON_CLOSED; size/price route PROVED insufficient (b free)'},
        'C': {'euler': 'unknown Euler prime e, alpha odd',
              'shape': 'N = X*D*H, X = 3^12*797161^96 (a square), D = Phi_97(797161) = s^2 K, '
                       'H = e^alpha K w^2',
              'known': 'K > 9e10; unconditional mass X*D = 10^1139 (10^1150 if e does not '
                       'divide D); e < 10^1192 (squared inequality); e < 10^1251 via '
                       'EMIT-SQUARE, e < 10^626 if the emitter base is outside D, e <= D if '
                       'e | D; conditional V floor 1693 (price machine omits alpha=1 unfixed '
                       'Euler emission)',
              'status': 'NON_CLOSED'}}
    out['honest_status'] = ('NON_CLOSED for A, B, C; no shard is closed. The three branches '
                            'are not added; B is proved not closable by size/price, A and C '
                            'remain open.')
    return out


# ---------------------------------------------------------------- (3,856)
def block3856():
    sys.path.insert(0, str(ROOT / 'Research/AstraFinalAfternoon2400/Three'))
    from Root856 import tariff, A as A856, X as X856, B as BB
    from math import isqrt
    out = {'key': [3, 856], 'shard': 'P3_I00149', 'baseline': '4793cb5a',
           'domain': {'E3': 'Euler prime external (q does not divide sigma(3^856)), alpha=1',
                      'window': '680 <= s = v3(q+1) <= 856 (exterior source s>=699, interior s>=680)',
                      'untouched': 'internal Euler (q | sigma(3^856)), alpha >= 3, and multipliers m > 1001'},
           'A_digits': digits(A856), 'X_digits': digits(X856),
           'window_cells': {'exterior': 322, 'interior': 358,
                            'note': 'frozen Proof856/Root856 (s,m mod 3) cells; not enumerated here'},
           'emitter_order_exclusion': {
               'survivors_before_records': 215, 'survivors_before_distinct_primes': 214,
               'duplicate_pair': (17, 827),
               'survivors_after': 0,
               'excluded_distinct_split': '47 no admissible order + 167 all order classes '
                                          'above size bound = 214 distinct primes',
               'required_m_1_5_17': 'fully excluded (530/531 composite + (17,827) no emitter)',
               'optional_m_le_1001': 'fully excluded (58904/59118 composite + 214 prime '
                                     'survivors, all no emitter)',
               'certificate': 'certs/Emitter856Orders.json + certs/Emitter856Residues.json.gz',
               'key_survivor': 'certs/Emitter856Key17827.json'},
           'residual': 'm > 1001 only (E3 external alpha=1); all other domains untouched'}
    return out


def main():
    r36 = block36()
    r312 = block312()
    r3856 = block3856()
    for name, obj in (('Residual36.json', r36), ('Residual312.json', r312),
                      ('Residual3856.json', r3856)):
        txt = json.dumps(obj, indent=1)
        (HERE / name).write_text(txt, encoding='utf-8')
        (HERE / 'certs' / name).write_text(txt, encoding='utf-8')
    print('(3,6) branches', list(r36['branches']))
    print('  alpha=1 residual cells:', {k: v['count'] for k, v in r36['residual'].items() if k.endswith('cells')})
    print('  high-alpha pairs:', {k: v['exact_high_alpha_pair_count'] for k, v in r36['residual'].items() if 'alpha_ge5' in k})
    print('(3,12) branches', list(r312['branches']))
    print('  floors', {k: v['V_floor10'] for k, v in r312['branches'].items()})
    eo = r3856['emitter_order_exclusion']
    print('(3,856) survivor records/distinct/after', eo['survivors_before_records'],
          eo['survivors_before_distinct_primes'], eo['survivors_after'])


if __name__ == '__main__':
    main()
