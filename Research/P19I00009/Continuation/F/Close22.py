"""Cold whole-cell closure of (12,22) across primary heights 4 and 2."""
from argparse import ArgumentParser
import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from H22 import E, F, O, P, R, S, abundant, registry
from H22Upper import check as upper_check
from Close64 import exact_split
from TightBank import cost
from PrimeFilter import accepts
import Roles
import Carrier as C

Q22 = 2327045795617566162131
Q3_A = 617002154980021221877
Q3_B = 49292374106090302022942442627316274159958528120306089531282059710970180318719949743171307
L2 = 144203384196897127
J2 = 954114434210501570648372039098416252193
J4 = 1255591597834166875777240751495781442371914895687402241133261

EXTRA_PRIMES = (
    Q3_A, Q3_B, J2, J4,
    660259664611042095356064619,
    22766174387492225616449945817492645978663304596792688661,
    477057217105250785324186019549208126097,
    23341906501764757177304510601462926930385316262644451302834907533046528040037,
    147916926316285633017019297075294412073585889169,
    2890086838663840701191,
    305088923342100124924344871,
    10393780803734573005151,
    2827859098329021982314308857303811,
    28138633416868053135783638190767641,
    78311, 233670461, 286393,
    633472438377845197,
    123401, 85032893684592811,
    461193637, 81423750155943007, L2,
    64661, 74521, 1926217481, 2523135431,
    207029, 2277859,
    737144839569731,
    104534761, 997917841,
    2473, 6373, 531684513091, 91132676620861,
    2411, 486128221,
    3739483307802787,
    8774921, 9010696199, 126789890431,
)
HINTS = (*F, *EXTRA_PRIMES)


def close_leaf(rows, scope, hints=HINTS):
    a, ns = abundant(rows, hints)
    if a > 2:
        return dict(scope=scope, closed=True, why='abundance',
                    strict_integer_gap=a.numerator - 2 * a.denominator)
    _, out, _ = E.state(rows)
    hs = {q: E.split(rows, q) for q in ns}
    no = [q for q, t in hs.items() if not t]
    odd_only = [q for q, t in hs.items() if t and all(i % 2 for i in t)]
    if no or sum(e % 2 for e in rows.values()) + len(odd_only) > 1:
        return dict(scope=scope, closed=True, why='mandatory', empty=no, multiple_euler=odd_only)
    old_cost, old_fermat = Roles.V.cost, Roles.V.fermat
    Roles.V.cost, Roles.V.fermat = cost, accepts
    try:
        for k in (3, 4):
            cand = sorted(
                (t for t in rows if t > 100 and R.C.valuation(out, t) < rows[t]),
                key=lambda t: t ** (rows[t] - R.C.valuation(out, t)),
                reverse=True,
            )[:k]
            if len(cand) < k:
                continue
            ts = tuple(cand)
            sc = Roles.screen(rows, ts, hints, layer='first')
            if sc['closed']:
                return dict(scope=scope, closed=True, why=sc.get('why') or f'screen_{k}',
                            targets=list(ts), floor=sc.get('floor'))
            if sc.get('nonlin_floor', 0) >= 2400 and not any(e % 2 for e in rows.values()):
                d = C.output(rows, ts, ns)
                env, pairs, free, _, _ = C.project(d)
                if not d['interior'] and not d['named_open'] and not free:
                    cs = [C.carrier(d, i, v, budget=350000, early=False) for i, v in enumerate(env) if v]
                    if all(x['complete'] and not x['open'] and not x['remaining'] for x in cs):
                        return dict(
                            scope=scope,
                            closed=True,
                            why=f'carrier_{k}',
                            targets=list(ts),
                            floor=sc.get('floor'),
                            nonlin_floor=sc.get('nonlin_floor'),
                            pairs=pairs,
                            carrier_crt=[x['stats'].get('crt', 0) for x in cs],
                        )
    finally:
        Roles.V.cost, Roles.V.fermat = old_cost, old_fermat
    raise AssertionError(('open_leaf', scope))


def check():
    assert __debug__
    up = upper_check()
    assert up['scope'] == [12, 22] and up['closed_heights'] == [6, 8, 10] and up['remaining'] == [2, 4]
    reg = registry((HERE / 'H22Primes.json', HERE / 'H22ClosePrimes.json'))
    old_reg = O.owner_registry
    O.owner_registry = lambda: reg
    try:
        assert all(reg(q) for q in HINTS)
        assert R.C.sigma(P, 2) == 3 * 7 * 19 * Q3_A * Q3_B
        assert R.C.sigma(P, 4) % (11 * 31 * 1021 * 78311 * 233670461) == 0
        assert R.C.sigma(Q22, 2) == 461193637 * 81423750155943007 * L2
        assert R.C.sigma(Q3_B, 2) % 286393 == 0
        assert R.C.sigma(Q3_A, 2) == 3 * 7 * 19 * J2
        assert R.C.sigma(Q3_A, 4) == 11 * 123401 * 85032893684592811 * J4

        root = {19: 30, Roles.T: 12, S: 22}
        primary = exact_split(root, P, [2, 4, 6, 8, 10])
        assert primary == up['split']

        axes = []
        leaves = []

        # Branch v_P(N) = 4
        r4 = {**root, P: 4}
        s4 = [12, 22, P, 4]
        ax_q22 = exact_split(r4, Q22, [2, 4, 6, 8, 10, 12, 14, 16, 18])
        axes.append(dict(scope=s4, **ax_q22))
        for eq in ax_q22['spectrum']:
            r_eq = {**r4, Q22: eq}
            s_eq = s4 + [Q22, eq]
            if eq == 2:
                ax_l2 = exact_split(r_eq, L2, [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22])
                axes.append(dict(scope=s_eq, **ax_l2))
                for el in ax_l2['spectrum']:
                    leaves.append(close_leaf({**r_eq, L2: el}, s_eq + [L2, el]))
            else:
                leaves.append(close_leaf(r_eq, s_eq))

        # Branch v_P(N) = 2
        r2 = {**root, P: 2}
        s2 = [12, 22, P, 2]
        ax_qb = exact_split(r2, Q3_B, [2, 4, 6])
        axes.append(dict(scope=s2, **ax_qb))
        for eb in ax_qb['spectrum']:
            r_eb = {**r2, Q3_B: eb}
            s_eb = s2 + [Q3_B, eb]
            if eb == 2:
                ax_qa = exact_split(r_eb, Q3_A, [1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16, 17, 18])
                axes.append(dict(scope=s_eb, **ax_qa))
                for ea in ax_qa['spectrum']:
                    r_ea = {**r_eb, Q3_A: ea}
                    s_ea = s_eb + [Q3_A, ea]
                    if ea == 4:
                        ax_j4 = exact_split(r_ea, J4, [1, 2, 4, 5])
                        axes.append(dict(scope=s_ea, **ax_j4))
                        for ej in ax_j4['spectrum']:
                            leaves.append(close_leaf({**r_ea, J4: ej}, s_ea + [J4, ej]))
                    elif ea == 2:
                        ax_j2 = exact_split(r_ea, J2, [1, 2, 4, 5, 6, 8, 9])
                        axes.append(dict(scope=s_ea, **ax_j2))
                        for ej in ax_j2['spectrum']:
                            leaves.append(close_leaf({**r_ea, J2: ej}, s_ea + [J2, ej]))
                    else:
                        leaves.append(close_leaf(r_ea, s_ea))
            else:
                leaves.append(close_leaf(r_eb, s_eb))

        assert all(x['closed'] for x in leaves)
        # Verify exact tree partition of P in {2, 4}
        nodes = {tuple(a['scope']): a for a in axes}
        leaf_map = {tuple(l['scope']): l for l in leaves}
        assert len(nodes) == len(axes) == 6 and len(leaf_map) == len(leaves)

        def verify_cover(sc):
            if sc in leaf_map:
                assert leaf_map.pop(sc)['closed']
                return
            nd = nodes.pop(sc)
            assert nd['first_unaffordable'] > max(nd['spectrum'])
            for h in nd['spectrum']:
                verify_cover(sc + (nd['owner'], h))

        verify_cover((12, 22, P, 4))
        verify_cover((12, 22, P, 2))
        assert not nodes and not leaf_map

        return dict(
            scope=[12, 22],
            closed=True,
            whole_closed=True,
            primary=primary,
            upper_closed=up['closed_heights'],
            upper_floors=up['bank'],
            axes=axes,
            leaf_count=len(leaves),
            leaves=leaves,
            remaining=[],
        )
    finally:
        O.owner_registry = old_reg


if __name__ == '__main__':
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--write-receipt', action='store_true')
    args = ap.parse_args()
    res = check()
    receipt_path = HERE / 'Close22Receipt.json'
    if args.write_receipt:
        receipt_path.write_text(json.dumps(res, sort_keys=True, indent=2) + '\n', encoding='ascii')
    elif args.check:
        assert json.loads(json.dumps(res, sort_keys=True)) == json.loads(receipt_path.read_bytes())
    print(json.dumps(res, sort_keys=True), flush=True)
