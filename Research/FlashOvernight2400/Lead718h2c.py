"""(7,18) h=2 prototype v3: enrich the free-node pool with owner edges from many historical packets,
then evaluate the frozen exact_leaf bound. Discovery-side only; final certification would re-check
primality (ECPP rows) and divisibility. Spurious edges are harmless: exact_leaf only recurses when
G % y == 0 actually holds."""
import sys, gzip, json
from math import gcd, prod
from pathlib import Path
sys.path.insert(0, r'Research/Session20261126')
from PivotCheck import exact_leaf, floor10, B

ROOT = Path(r'E:\PerfectNumbers')
E, P = 18, 4534166740403
H = 2


def load(p):
    b = p.read_bytes()
    if p.suffix == '.gz':
        b = gzip.decompress(b)
    return json.loads(b)


def harvest(obj, edges, roots_out):
    """Recursively collect candidate (child, parent) integer pairs from known packet shapes."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ('owners', 'edges', 'extra') and isinstance(v, list):
                for e in v:
                    if isinstance(e, (list, tuple)) and len(e) == 2 and isinstance(e[0], int) and isinstance(e[1], int) \
                            and e[0] > 2 and e[1] > 2 and e[0] % 2 == 1 and e[1] % 2 == 1:
                        edges.add((e[0], e[1]))
            elif k in ('roots', 'primes') and isinstance(v, list):
                for q in v:
                    if isinstance(q, int) and q > 2 and q % 2 == 1:
                        roots_out.add(q)
            else:
                harvest(v, edges, roots_out)
    elif isinstance(obj, list):
        for x in obj:
            harvest(x, edges, roots_out)
    return edges, roots_out


paths = []
for pat in ('Research/NightSevenForest/Release/*.json.gz',
            'Research/FinalNight2400/LowSeven/*.json.gz',
            'Research/DualKeyBreakthrough2400/A/Graft*.json',
            'Research/DualKeyBreakthrough2400/A/Split*.json',
            'Research/DualKeyBreakthrough2400/A/Nested*.json',
            'Research/DualKeyBreakthrough2400/A/Four*.json',
            'Research/DualKeyBreakthrough2400/A/Boost*.json',
            'Research/Conserved2400/E/Growth*.json',
            'Research/Conserved2400/E/Aug/*.json'):
    paths += sorted(ROOT.glob(pat))
print('harvest files', len(paths))
edges = set()
bank = set()
for p in paths:
    try:
        obj = load(p)
    except Exception as ex:
        print('skip', p.name, type(ex).__name__)
        continue
    harvest(obj, edges, bank)
print('candidate edges', len(edges), 'declared prime slots', len(bank))

# single-owner assignment graph: child -> list of parents (deterministically choose smallest parent)
parent_pool = {}
for q, z in edges:
    parent_pool.setdefault(q, set()).add(z)

# h=2 state
X = 7 ** E * P ** H
S = (7 ** (E + 1) - 1) // 6 * ((P ** (H + 1) - 1) // (P - 1))
D = S
for q in (7, P):
    while D % q == 0:
        D //= q
roots = sorted({31, 199, 229, 373, 419, 8263, 4721697244987})
assert prod(roots) == D, (prod(roots), D)
print('roots', roots)

prefix = {7, P}
assigned = {}
nodes = set(roots)
changed = True
while changed:
    changed = False
    for y, ps in parent_pool.items():
        if y in nodes or y in prefix or y <= 2:
            continue
        cand = sorted(ps & nodes)
        if cand:
            assigned[y] = cand[0]
            nodes.add(y)
            changed = True
owners = sorted(assigned.items())
print('reachable nodes', len(nodes), 'assigned edges', len(owners))
for head in (64, 128, 256):
    v = exact_leaf([(7, E), (P, H)], roots, owners, head)
    print('head', head, 'bound bits', v.bit_length(), 'floor', floor10(v), '>B', v > B)
