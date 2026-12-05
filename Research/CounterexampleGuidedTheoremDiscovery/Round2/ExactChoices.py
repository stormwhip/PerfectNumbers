"""Exact finite signed return-column support; caller must prove tail coverage.

A group represents one real base (or one certified aggregate tail), with a
finite set of alternative (signed returns, Euler slots, mass lower bound)
triples. Caller includes absence only when justified. An unfinished state
cap yields None, never an infeasibility claim. This kernel does not authorize
an OPN prune by itself: group coverage and disjoint mass are external premises.
"""


def support(groups, target, euler_slots, cap, *, max_states=100_000):
    target = tuple(target)
    groups = [list(g) for g in groups]
    ndim = len(target)
    if (type(cap) is not int or cap < 1 or type(max_states) is not int or max_states < 1
            or type(euler_slots) is not int or euler_slots not in (0, 1)
            or any(type(v) is not int for v in target)):
        raise ValueError('invalid projection budget, balance, or Euler slots')
    if any(len(vec) != ndim or any(type(v) is not int for v in vec)
           or type(e) is not int or e not in (0, 1) or type(m) is not int or m < 1
           for g in groups for vec, e, m in g):
        raise ValueError('invalid column')
    zero = (0,)*(ndim+1)
    wanted = (*target, euler_slots)

    def combine(tables, group):
        after = {}
        for key, mass in tables.items():
            for vec, e, price in group:
                if key[-1]+e > euler_slots or mass > cap//price:
                    continue
                dst = (*[key[i]+v for i, v in enumerate(vec)], key[-1]+e)
                new = mass*price
                old = after.get(dst)
                if old is None or new < old:
                    after[dst] = new
                    if len(after) > max_states:
                        return None
        return after

    def tables(order):
        snapshots = [{zero: 1}]
        for group in order:
            next_table = combine(snapshots[-1], group)
            if next_table is None:
                return None
            snapshots.append(next_table)
        return snapshots

    forward, reverse = tables(groups), tables(reversed(groups))
    if forward is None or reverse is None:
        return None
    minima = []
    for i, group in enumerate(groups):
        left, right = forward[i], reverse[len(groups)-i-1]
        if len(left) > len(right):
            left, right = right, left
        one = []
        for vec, e, price in group:
            rest = tuple(a-b for a, b in zip(wanted, (*vec, e)))
            best = None
            for key, mass in left.items():
                if mass > cap//price or key[-1] > rest[-1]:
                    continue
                other = right.get(tuple(a-b for a, b in zip(rest, key)))
                if other is not None:
                    bound = mass*price*other
                    if bound <= cap and (best is None or bound < best):
                        best = bound
            one.append(best)
        minima.append(one)
    return {'minimum': forward[-1].get(wanted), 'option_minima': minima,
            'peak_states': max(len(t) for t in (*forward, *reverse))}
