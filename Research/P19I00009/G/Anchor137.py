"""Independent anchored composition of partial + final 137 packets, never a whole-pair closure."""
from fractions import Fraction
from functools import cache
import json
from math import gcd, isqrt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Rebuild import A, B, N, P, Q, T, add, arithmetic, registry, seed, split, value, verify_summary, vp
sys.path.insert(0, str(N/'LeadCells'))
sys.path.insert(0, str(P))
from BanCost import cost
import ManyTargets as Price


def run():
    assert __debug__
    end = value(P/'End16.json.gz')
    audit = {'split': 0, 'native_closed': 0, 'prices': 0, 'generator_checks': 0,
             'min_receiver_minus_length': None, 'min_price_floor': None}
    results = {}
    old_lift = Price.lift
    price_reg = None

    @cache
    def divisors(d):
        return [p for p in range(2, d+1) if d%p == 0 and all(p%k for k in range(2, isqrt(p)+1))]

    def audited_lift(p, d, j):
        assert price_reg(p)
        return lift_values(p,d,j)

    @cache
    def lift_values(p, d, j):
        assert d > 1 and (p-1)%d == 0 and gcd(p,d) == 1 and j > 0
        got = old_lift(p,d,j)
        m = p**j
        phi = d
        for k in divisors(d):
            phi = phi//k*(k-1)
        assert len(got) == len(set(got)) == phi
        for r in got:
            assert 0 < r < m and pow(r,d,m) == 1
            assert all(pow(r,d//k,p) != 1 for k in divisors(d))
        assert len({r%p for r in got}) == phi
        audit['generator_checks'] += 1
        return got

    def visit(rows, entry, depth, reg, permit_open=False):
        x, out, d, live = arithmetic(rows)
        assert live and 2 <= depth <= 256
        kind = entry[0]
        if kind == '?':
            assert entry == ['?'] and permit_open and depth == 3
            return False
        if kind == 'n':
            _, tree = entry
            result = verify_summary(seed(rows), tree, registry=reg, depth_limit=256-depth, collect_open=False)
            assert result.proved and result.open_leaves == 0
            audit['native_closed'] += result.closed_leaves
        elif kind == 'c':
            _, targets, hints = entry
            assert targets and len(targets) == len(set(targets))
            rr = dict(rows)
            cap = B//x
            for p in targets:
                assert p in rr and reg(p) and rr[p] > vp(out,p)
                margin = p-(cap.bit_length()+1)
                assert margin > 0
                old = audit['min_receiver_minus_length']
                audit['min_receiver_minus_length'] = margin if old is None else min(margin,old)
            assert len(set(hints)) == len(hints) and all(reg(p) and d%p == 0 for p in hints)
            lower = cost(rr, tuple(targets), hints)
            assert lower and all(Fraction(z) > B for z in lower[:2])
            floor = len(str(min(lower[:2]).numerator//min(lower[:2]).denominator))-1
            old = audit['min_price_floor']
            audit['min_price_floor'] = floor if old is None else min(floor,old)
            audit['prices'] += 1
        elif kind == 's':
            _, p, *parts = entry
            children = parts[-1]
            assert reg(p) and len(parts) in (1,2)
            hs, _, _ = split(rows,p)
            assert set(children) == set(map(str,hs))
            audit['split'] += 1
            for h in hs:
                child = children[str(h)]
                # End16 uses [c, [targets,hints]] below its final split.
                if child[0] == 'c' and len(child) == 2:
                    child = ['c', *child[1]]
                assert visit(add(rows,p,h),child,depth+1,reg)
        else:
            raise ValueError(kind)
        return True

    used = set()
    Price.lift = audited_lift
    try:
        for s in (16,18):
            p = value(P/f'KGe16x{s}Partial.json.gz')
            reg = registry(p,end)
            price_reg = reg
            Price.O.owner_registry = lambda: reg
            rows = ((19,30),(T,2),(Q[2],6),(A,16),(187304926621,s))
            assert all(reg(q) for q, _ in rows) and reg(137)
            root = p['proof']
            assert root[:3] == ['s',137,'I']
            hh, tail, forced = split(rows,137)
            assert set(root[3]) == set(map(str,hh))
            old_open, remaining, replaced = [], [], []
            for h in hh:
                local = root[3][str(h)]
                r = add(rows,137,h)
                if visit(r,local,3,reg,permit_open=True):
                    continue
                old_open.append(h)
                k = f'KGe16x{s}I{h}'
                if k not in end['rows']:
                    remaining.append(h)
                    continue
                assert k not in used and re.fullmatch(r'KGe16x(16|18)I\d+',k)
                assert visit(r,end['rows'][k],3,reg)
                replaced.append(h)
                used.add(k)
            assert remaining
            results[s] = {'split_live': hh, 'split_tail': tail, 'v137_prepaid': forced,
                          'parent_open': old_open, 'replaced': replaced, 'remaining': remaining}
    finally:
        Price.lift = old_lift
    assert set(end['rows']) == used and len(used) == 6
    assert results[16]['remaining'] == [6,10,36,40,42,46,48]
    assert results[18]['remaining'] == [4,6,10]
    print(json.dumps({'by_secondary_height':results,'audit':audit},sort_keys=True))


if __name__ == '__main__':
    run()
