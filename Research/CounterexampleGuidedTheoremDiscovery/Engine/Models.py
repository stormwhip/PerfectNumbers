"""Integer ablation of a restricted single ordinary-supplier projection.

No OPN branch is required to have one supplier for all its returns. The
projection is a cheap way to detect when this hypothesized topology breaks.
"""
from collections import defaultdict
from functools import lru_cache
from math import gcd, prod


def size_indices(room, qmin):
    power = qmin * qmin
    step = power
    n = 3
    while power <= room:
        yield n
        n += 2
        power *= step


@lru_cache(maxsize=8192)
def masks(r, need, maximum):
    odd = (r - 1) // ((r - 1) & (1 - r))
    ramified = r ** need
    weak = strict = 0
    for j, n in enumerate(range(3, maximum+1, 2)):
        order = gcd(n, odd) > 1
        if order or n % r == 0:
            weak |= 1 << j
        if order or n % ramified == 0:
            strict |= 1 << j
    return weak, strict


def projection(row):
    ar = row["arithmetic"]
    if not ar.get("required_returns") or not ar.get("fixed_mass"):
        return None
    targets = [(int(r), int(b)) for r, b in ar["required_returns"]]
    if any(r < 3 or r % 2 == 0 or b < 1 for r, b in targets) or len({r for r, _ in targets}) != len(targets):
        raise ValueError("invalid receiver rows")
    mass = int(ar["fixed_mass"])
    if mass < 1:
        raise ValueError("invalid fixed mass")
    bound = int(ar["bound"]) if "bound" in ar else 10**ar.get("bound_exponent", 2400)
    room = bound // mass
    excluded = {int(p) for p in ar.get("banned_primes", ())}
    excluded.update(int(p) for p, _ in ar.get("fixed_rows", ()))
    qmin = 3
    while qmin in excluded:
        qmin += 2
    maximum = max(size_indices(room, qmin), default=1)
    mask = (1 << ((maximum-1)//2))-1
    local = []
    for r, b in targets:
        local.append(masks(r, b, maximum))
    weak = strict = mask
    for a, b in local:
        weak &= a
        strict &= b
    required = prod(r**b for r, b in targets)
    # sigma(q^a) < (q/(q-1))*q^a <= qmin/(qmin-1)*room.
    geometric = required * (qmin-1) < room*qmin
    return {"bare_budget": bool(mask) and geometric,
            "independent_receiver_index": geometric and all(a for a, _ in local),
            "common_receiver_index": geometric and bool(weak),
            "common_index_with_ramified_gap": geometric and bool(strict)}


def measure(rows, holdout=()):
    data = defaultdict(lambda: {"sample": 0, "infeasible": defaultdict(int)})
    held = {tuple(key) for key in holdout}
    for row in rows:
        if row["status"] != "OPEN":
            continue
        result = projection(row)
        if result is None:
            continue
        group = data[",".join(map(str, row["key"]))]
        group["split"] = "holdout" if tuple(row["key"]) in held else "training"
        group["sample"] += 1
        for model, possible in result.items():
            group["infeasible"][model] += not possible
    return {"classification": "single ordinary supplier hypothesis only (not state exclusions)",
            "fixed_samples_by_key": dict(sorted(data.items()))}
