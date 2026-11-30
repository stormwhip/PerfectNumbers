"""(7,18) h=2 prototype: build a greedy certified-node forest and evaluate the frozen exact_leaf bound.
Discovery-side only; prints statistics. No claim accepted until primes are ECPP-certified offline."""
import sys, json
from math import gcd, prod
from functools import cache
sys.path.insert(0, r'Research/Session20261126')
sys.path.insert(0, r'Research/FlashOvernight2400')
from PivotCheck import exact_leaf, floor10, B
import sympy

E = 18
P = 4534166740403
BAN = 19
H = 2


def sig(z, j):
    return (z ** (j + 1) - 1) // (z - 1)


def strip_pool(u, pool):
    g = gcd(u, pool)
    while g != 1:
        u //= g
        g = gcd(u, pool)
    return u


X = 7 ** E * P ** H
S = sig(7, E) * sig(P, H)
D = strip_pool(S, 7)  # then strip P
D = strip_pool(D, P)
print('D bits', D.bit_length())
fac = sympy.factorint(D)
print('D factors', {k: v for k, v in sorted(fac.items())})
roots = sorted(fac)
assert all(sympy.isprime(r) for r in roots)
known = {7, P}
prefix = {7, P}

# certified candidate bank from the frozen Low18 packet (only used to *discover* children; primes rechecked)
import gzip
from pathlib import Path
ROOT = Path(r'E:\PerfectNumbers')
raw = json.loads(gzip.decompress((ROOT / 'Research/FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))
bank = {int(k) for k in raw['ecpp']}
for row in raw['cases'].values():
    bank.update(row['roots'])
    for q, z in row['owners']:
        bank.add(q)
bank = {q for q in bank if q > 2}
print('bank size', len(bank))

# candidate node pool: roots + bank primes that divide some sigma(z^j) for known nodes
edges = {}      # child -> parent (single owner)
kids = {}
nodes = set(roots)
frontier = sorted(roots)
JMAX = 64
pool0 = prod(prefix) * prod(roots)
for z in frontier:
    c = fac.get(z, 1)
    for j in range(c + c % 2, JMAX + 1, 2):
        G = sig(z, j)
        if gcd(G, BAN) != 1:
            continue
        u = strip_pool(G, pool0)
        if u == 1:
            continue
        # only discover factors of manageable remaining cofactor
        if u.bit_length() <= 160:
            for y in sympy.factorint(u):
                if y > 2 and sympy.isprime(y) and y not in known:
                    known.add(y)
                    if y not in edges and y not in roots:
                        edges[y] = z
print('discovered nodes', len(known), 'edges', len(edges))


def lower(roots_, owners_, head):
    parts = [(7, E), (P, H)]
    return exact_leaf(parts, roots_, owners_, head)


parts = [(7, E), (P, H)]
for head in (32, 64, 128):
    roots_now = sorted(fac)
    owners_now = sorted(edges.items())
    v = exact_leaf(parts, roots_now, owners_now, head)
    print('head', head, 'bound bits', v.bit_length(), 'floor10', floor10(v), '>B', v > B)
