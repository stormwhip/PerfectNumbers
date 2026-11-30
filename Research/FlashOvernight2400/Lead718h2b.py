"""(7,18) h=2 prototype v2: reuse the global donor edge pool discovered in all 30 historical fibers.
Edges are only *candidate* pairs; exact_leaf rechecks actual divisibility G % y == 0 at every exponent,
so spurious edges cannot create a false bound. Single owner per non-root node is enforced."""
import sys, gzip, json
from math import gcd, prod
from pathlib import Path
sys.path.insert(0, r'Research/Session20261126')
from PivotCheck import exact_leaf, floor10, B

ROOT = Path(r'E:\PerfectNumbers')
E, P = 18, 4534166740403
raw = json.loads(gzip.decompress((ROOT / 'Research/FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))
cases = raw['cases']


def sig(z, j):
    return (z ** (j + 1) - 1) // (z - 1)


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


# global candidate edge pool: (child -> set of possible parents), from all historical fibers
parent_pool = {}
for tag, row in cases.items():
    for q, z in row['owners']:
        parent_pool.setdefault(q, set()).add(z)
bank = set(parent_pool) | set(raw['ecpp']) | {q for row in cases.values() for q in row['roots']}
allroots = {q for row in cases.values() for q in row['roots']}
print('global bank', len(bank), 'children pool', len(parent_pool))

# h=2 state
H = 2
X = 7 ** E * P ** H
S = sig(7, E) * sig(P, H)
D = nonsupport(S, 7 * P)
fac = {31: 1, 199: 1, 229: 1, 373: 1, 419: 1, 8263: 1, 4721697244987: 1}
assert prod(r ** a for r, a in fac.items()) == D
roots = sorted(fac)
print('h=2 roots', roots, 'D bits', D.bit_length())

prefix = {7, P}
assigned = {}          # child -> parent
nodes = set(roots)
changed = True
while changed:
    changed = False
    for y in list(parent_pool):
        if y in nodes or y in prefix or y <= 2:
            continue
        # prefer a parent that is already a node and whose candidate edge has a chance
        cand = sorted(parent_pool[y] & nodes)
        if cand:
            assigned[y] = cand[0]
            nodes.add(y)
            changed = True
owners = sorted(assigned.items())
print('reachable nodes', len(nodes), 'assigned edges', len(owners))
for head in (64, 128, 256):
    v = exact_leaf([(7, E), (P, H)], roots, owners, head)
    print('head', head, 'bound bits', v.bit_length(), 'floor', floor10(v), '>B', v > B)
