"""Fast incremental re-implementation of Compose.Forest.lower() for discovery.

Semantics are identical to Nov25/Compose/Compose.py Forest.node/lower for the
scheme used by the sealed root-34 packets (present empty, one Euler coupon).
The stripped pool U grows monotonically as owners are attached, so residual
nonsupport values are cached and updated incrementally instead of recomputing
gcds against the (huge) pool.  Acceptance never uses this file.
"""
from functools import lru_cache
from math import gcd, prod

B = 10 ** 2400


def valuation(x, p):
    v = 0
    while x % p == 0:
        x //= p
        v += 1
    return v


@lru_cache(maxsize=2000000)
def sigma(z, f):
    return (z ** (f + 1) - 1) // (z - 1)


def sigma_odd(z, f):
    return sigma(z, f) // (2 if f % 2 else 1)


class FastForest:
    def __init__(self, state, roots, owners, head, record=False):
        s = self.s = state
        self.roots = tuple(roots)
        self.owners = dict(owners)
        self.head = head
        self.record = record
        self.log = {} if record else None
        self.V = set(roots) | set(self.owners)
        self.c = {q: max(1, valuation(s.D, q)) for q in roots}
        self.base = s.base // prod(q ** valuation(s.D, q) for q in roots)
        self.kids = {q: [] for q in self.V}
        for q, z in self.owners.items():
            self.kids[z].append(q)
        self.U = s.X * s.D * prod(self.owners)
        self.U2 = {q: prod(self.kids[q]) for q in self.V}
        self.cache = {}
        self.memo = {}

    def add_owner(self, q, parent):
        self.owners[q] = parent
        self.V.add(q)
        self.kids.setdefault(parent, []).append(q)
        self.kids[q] = []
        self.U *= q
        self.U2[parent] = self.U2.get(parent, 1) * q
        self.U2[q] = 1
        for key, (size, C) in list(self.cache.items()):
            if C % q == 0:
                while C % q == 0:
                    C //= q
                self.cache[key] = (size, C)
        self.memo.clear()

    def move_owner(self, q, parent):
        old = self.owners[q]
        if old == parent:
            return False
        if parent in self.subtree(q):
            return False      # would create a cycle: parent below q
        self.kids[old].remove(q)
        self.kids[parent].append(q)
        self.owners[q] = parent
        self.U2[old] = prod(self.kids[old])
        self.U2[parent] = self.U2[parent] * q
        self.memo.clear()
        return True

    def subtree(self, z):
        out = set()
        stack = [z]
        while stack:
            u = stack.pop()
            if u in out:
                continue
            out.add(u)
            stack.extend(self.kids.get(u, ()))
        return out

    def entry(self, z, f):
        key = (z, f)
        got = self.cache.get(key)
        if got is not None:
            return got
        size = z ** f
        C = sigma_odd(z, f)
        while (g := gcd(C, self.U)) > 1:
            C //= g
        self.cache[key] = (size, C)
        return size, C

    # -- exactly Compose.Forest.permitted / euler -------------------------
    def permitted(self, z, f):
        bad = self.s.bad
        return all((f + 1) % b if z % b == 1 else pow(z, f + 1, b) != 1
                   for b in bad)

    def euler(self, z):
        return z % 4 == 1 and all((z + 1) % b for b in self.s.bad)

    def node(self, z, h, m):
        key = (z, h, m)
        if key in self.memo:
            return self.memo[key]
        if m == 1:
            ms = ((0, False),) if self.s.fixed_euler else ((3, False), (2, True))
            result = min((self.node(z, h, k), k) for k, sp in ms
                         if not sp or self.euler(z))
            self.memo[key] = result[0]
            if self.log is not None:
                self.log[key] = result[1]
            return result[0]
        sp = m == 2
        step = 4 if sp else 2
        f = h + ((1 - h) % 4 if sp else h % 2)
        best = B + 1
        choice = None
        count = 0
        while count < self.head:
            size, Cv = self.entry(z, f)
            if size >= best:
                break
            if self.permitted(z, f):
                count += 1
                S = sigma_odd(z, f)
                value = size * Cv
                active = []
                marked = None
                live = gcd(S, self.U2[z])
                for q in (self.kids[z] if live > 1 else ()):
                    if live % q:
                        continue
                    a = valuation(S, q)
                    full = self.node(q, a, 0)
                    value *= full
                    active.append((q, a))
                    if m == 3:
                        r = full - self.node(q, a, 1)
                        if r > 0 and marked is None:
                            marked = (q, a, full, r)
                        elif r > 0 and r * marked[2] > marked[3] * full:
                            marked = (q, a, full, r)
                if marked is not None:
                    value = value // marked[2] * (marked[2] - marked[3])
                if value < best:
                    best = value
                    choice = (f, Cv, active, marked)
            f += step
        size, Cv = self.entry(z, f)
        if size < best:
            best = size
            choice = (f, 0, [], None)
        self.memo[key] = best
        if self.log is not None:
            self.log[key] = choice
        return best

    def witness(self, marked):
        def walk(z, c, m):
            if m == 1:
                m = self.log[(z, c, 1)]
            f, Cv, active, margin = self.log[(z, c, m)]
            yield z, f, Cv
            for q, h in active:
                yield from walk(q, h, 1 if margin and q == margin[0] else 0)
        for z, h in self.c.items():
            yield from walk(z, h, 1 if z == marked else 0)

    def lower(self):
        self.memo.clear()
        vals = [self.node(z, h, 0) for z, h in self.c.items()]
        w = self.base * prod(vals)
        b = w
        mark = None
        if not self.s.fixed_euler:
            for (z, h), c in zip(self.c.items(), vals):
                v = w // c * self.node(z, h, 1)
                if v < b:
                    b = v
                    mark = z
        return b, mark
