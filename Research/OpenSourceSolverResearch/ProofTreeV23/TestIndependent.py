"""Independent small-number oracles and adversarial tests for V23.

The model checked here is a necessary relaxation of odd perfection, not a
search for an actual odd perfect number: it enforces exact rows, divisibility
by their sigma output, and the Euler restrictions on all required factors.
"""
from collections import Counter
from math import lcm, prod
from pathlib import Path
from random import Random
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import Arithmetic
import Check
import Search


def factor(n):
    """Trial division is intentionally independent of the checker."""
    out = Counter()
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] += 1
            n //= d
        d += 1
    if n > 1:
        out[n] += 1
    return out


def sigma(p, e):
    return sum(p**k for k in range(e + 1))


def requirements(state):
    rows, banned, present = state
    output = Counter()
    for p, e in rows:
        output.update(factor(sigma(p, e)))
    output.pop(2, None)
    x = prod(p**e for p, e in rows)
    s = prod(sigma(p, e) for p, e in rows)
    named = {p: output.pop(p, 0) for p, _ in rows}
    over_capacity = any(named[p] > e for p, e in rows)
    if s > 2*x or over_capacity or banned.intersection(output.keys() | present | dict(rows).keys()):
        return None
    for p in present:
        output[p] = max(output[p], 1)
    return x, output


def completion_min(state):
    requirements_result = requirements(state)
    if requirements_result is None:
        return None
    x, output = requirements_result
    occupied = any(e % 2 for _, e in state[0])
    # None is the permissive alternative where we don't charge for a new,
    # unmentioned Euler prime. Otherwise charge the smallest Euler exponent.
    owners = [None] + [p for p in output if not occupied and p % 4 == 1]
    return min(x * prod(p**next(e for e in range(lo, lo + 4)
                                if e % (4 if p == owner else 2) == (p == owner))
                        for p, lo in output.items()) for owner in owners)


def brute_domain(state, p, bound):
    req = requirements(state)
    if req is None:
        return []
    x, output = req
    other = x * prod(q**c for q, c in output.items() if q != p)
    occupied = any(e % 2 for _, e in state[0])
    out = []
    e = 0
    while other * p**e <= bound:
        if e >= output[p] and (e % 2 == 0 or (not occupied and p % 4 == e % 4 == 1)):
            out.append(e)
        e += 1
    return out


def random_states(count):
    rng = Random(230917)
    primes = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for _ in range(count):
        support = sorted(rng.sample(primes, rng.randrange(5)))
        euler = rng.choice([None] + [p for p in support if p % 4 == 1])
        rows = tuple((p, rng.choice((1, 5) if p == euler else (2, 4, 6))) for p in support)
        present = frozenset(rng.sample([p for p in primes if p not in support], rng.randrange(3)))
        banned = frozenset(rng.sample(primes, rng.choice((0, 0, 0, 1, 2))))
        state = rows, banned, present
        p = rng.choice([p for p in primes if p not in banned and p not in support])
        yield state, p, rng.choice((2, 3, 6, 7, 11, 31, 32, 50)), rng.randrange(1, 23)


def query(rows=(), ban=(), present=(), digits=4):
    return dict(digits=digits, registry={}, scopes={
        'audit': dict(rows=[list(row) for row in rows], ban=list(ban), present=list(present))})


def certificate(q, tree, lemmas=()):
    return dict(schema='V23FIN1', query_sha256=Check.identity(q), rough=2,
                lemmas=list(lemmas), trees={'audit': tree})


class ArithmeticTests(unittest.TestCase):
    def test_gcd_provenance_against_trial_valuation_vectors(self):
        rng = Random(57417)
        cases = [[1, 1], [], [12, 18, 144, 12], [15, 225, 15**3], [31**2 * 7, 31*11]]
        for _ in range(800):
            cases.append([prod(p**rng.randrange(4) for p in (3, 5, 7, 11, 13))
                          for _ in range(rng.randrange(7))])
        for blocks in cases:
            atoms = Arithmetic.gcd_basis(blocks)
            by_block = [factor(b) for b in blocks]
            visited = set()
            for v, row in atoms:
                prime_powers = factor(v)
                self.assertFalse(visited.intersection(prime_powers))
                visited.update(prime_powers)
                for p, m in prime_powers.items():
                    self.assertEqual([m*row.get(i, 0) for i in range(len(blocks))],
                                     [f.get(p, 0) for f in by_block], (blocks, atoms))
            self.assertEqual(visited, {p for f in by_block for p in f})
        atoms = Arithmetic.gcd_basis([31**2 * 7, 31*11])
        self.assertEqual(dict(atoms)[31], {0: 2, 1: 1})
        self.assertEqual(lcm(*((3, 5)[i] for i in dict(atoms)[31])), 15)
        self.assertEqual(Arithmetic.anonymous_premium(31, 15, 2), (31, False))

    def test_cyclotomic_products_and_prime_order_after_ramification(self):
        shared = []
        ramified = []
        for p in (3, 5, 7, 11, 13, 17, 19):
            for length in range(2, 9):
                parts = Arithmetic.cyclotomic(p, length)
                self.assertEqual(tuple(i for i, _ in parts), tuple(i for i in range(2, length + 1) if length % i == 0))
                self.assertEqual(prod(v for _, v in parts), sigma(p, length - 1))
                for i, v in parts:
                    for q, e in factor(v).items():
                        if i % q == 0:
                            ramified.append((p, i, q))
                            continue
                        actual = next(j for j in range(1, i + 1) if pow(p, j, q) == 1)
                        self.assertEqual(actual, i)
                        if q != 2:
                            shared.append((i, q**e))
        self.assertIn((7, 3, 3), ramified)  # order is 1, not 3
        self.assertIn((11, 5, 5), ramified)  # order is 1, not 5
        indices, blocks = zip(*shared)
        found_compound_order = False
        for v, powers in Arithmetic.gcd_basis(blocks):
            order = lcm(*(indices[i] for i in powers))
            found_compound_order |= len({indices[i] for i in powers}) > 1
            for q in factor(v):
                self.assertEqual((q - 1) % order, 0)
        self.assertTrue(found_compound_order)

    def test_premium_arithmetic_progression_boundaries(self):
        premium = Arithmetic.anonymous_premium
        self.assertEqual(premium(7, 3, 2), (7, False))
        self.assertEqual(premium(19, 3, 7), (19, False))
        self.assertEqual(premium(31, 3, 19), (31, False))
        self.assertEqual(premium(13, 3, 7), (13, True))
        self.assertEqual(premium(13, 3, 6), (7, True))  # no assumption that first class member is refundable as prime
        self.assertEqual(premium(73, 4, 17), (21, True))  # 21 need not be prime
        self.assertEqual(premium(19**2, 3, 2), (1, False))

    def test_kernel_floor_against_factored_atoms(self):
        rng = Random(17143)
        max_steps = {0, 1, 2, 32, 400}
        for order in (2, 3, 4, 5, 6, 7, 8, 15, 21, 32):
            choices = [n for n in range(3, 1750, 2) if (n-1) % order == 0 and factor(n) == {n: 1}]
            for _ in range(100):
                factors = dict(zip(rng.sample(choices, 4),
                                   (rng.randrange(1, 5) for _ in range(4))))
                kernel = prod(p for p, e in factors.items() if e % 2)
                if kernel == 1:
                    continue
                v = prod(p**e for p, e in factors.items())
                rough = rng.randrange(2, min(factors))
                for steps in max_steps:
                    computed = Arithmetic.kernel_floor(v, order, rough, attempts=steps)
                    self.assertLessEqual(computed, kernel, (v, factors, order, rough, steps))
                    self.assertGreater(computed, rough)
                    self.assertEqual(computed % 8, v % 8)
                    self.assertEqual(computed % order, 1)
        # Exact candidate is hit; the quotient's being a square is essential.
        self.assertEqual(Arithmetic.kernel_floor(13*7**2, 3, 2), 13)
        self.assertEqual(Arithmetic.kernel_floor(13*67, 3, 2, attempts=0), 7)
        self.assertEqual(Arithmetic.kernel_floor(13*67, 3, 2, attempts=1), 31)
        self.assertEqual(Arithmetic.kernel_floor(13*67, 3, 2), 775)

    def test_composite_kernel_refund_replaces_full_price(self):
        floor = Arithmetic.floor
        d = 871  # sigma(29^2) = 13 * 67: Euler can pay 13, but cannot pay 67.
        bare = 29**2 * d
        state = ((29, 2),), set(), set()
        self.assertEqual(floor(*state, bare*7, 2), (None, bare*7, d))
        self.assertEqual(floor(*state, bare*7 - 1, 2), ('atom-size', bare*7, d))
        # Named 997 has refund ratio 997 > anonymous ratio 775/7. Pay full
        # anonymous kernel price, not both refundable discounts.
        self.assertEqual(floor(state[0], set(), {997}, 10**20, 2), (None, bare*997*775, d))
        # Named 17 loses to the anonymous ratio. Using that refund leaves the
        # unconditional mod-4 witness and still squares the named 17.
        self.assertEqual(floor(state[0], set(), {17}, 10**20, 2), (None, bare*17**2*7, d))
        # Fixed Euler 5^1 permits neither refund. Its sigma produces q=3.
        self.assertEqual(floor(((5, 1), (29, 2)), set(), {17}, 10**20, 2),
                         (None, bare*5*3**2*17**2*775, d*3))

    def test_refund_and_size_boundaries(self):
        floor = Arithmetic.floor
        # One refund, not two; already occupied Euler slot permits no refund.
        self.assertEqual(floor((), set(), {5, 13}, 325, 2), (None, 325, 1))
        self.assertEqual(floor((), set(), {5, 13}, 324, 2), ('atom-size', 325, 1))
        self.assertEqual(floor((), set(), {5, 13}, 64, 2), ('bare-size', 65, 1))
        self.assertEqual(floor(((5, 1),), set(), {13}, 10**9, 2), (None, 5*3**2*13**2, 3))
        # For 7^2, q=3 is ramified, while q=19 admits no Euler refund.
        self.assertEqual(floor(((7, 2),), set(), set(), 10**9, 2), (None, 49*57*3*7, 57))
        self.assertEqual(floor(((7, 2),), set(), set(), 10**9, 19), (None, 49*57*3*19, 57))
        # Forced prime 13 also listed as present must never be counted twice.
        self.assertEqual(floor(((3, 2),), set(), {13}, 10**9, 2), (None, 117, 13))

    def test_factored_relaxation_fuzz(self):
        checked = 0
        for state, _, rough, digits in random_states(750):
            with self.subTest(state=state, rough=rough, digits=digits):
                model = completion_min(state)
                bound = 10**digits
                why, lower, output = Arithmetic.floor(*state, bound, rough)
                if model is None:
                    self.assertIsNotNone(why)
                    continue
                checked += 1
                if why is not None:
                    self.assertGreater(model, bound)
                else:
                    self.assertLessEqual(lower, model)
                    self.assertLessEqual(lower, bound)
                    self.assertEqual(output, prod(p**e for p, e in requirements(state)[1].items()
                                                  if any(sigma(q, a) % p == 0 for q, a in state[0])))
                why, lower, _ = Arithmetic.floor(*state, model, rough)
                self.assertIsNone(why)
                self.assertLessEqual(lower, model)
        self.assertGreater(checked, 500)


class CoverageTests(unittest.TestCase):
    def test_domain_brute_fuzz(self):
        for state, p, _, digits in random_states(1000):
            bound = 10**digits
            self.assertEqual(Check.domain(state, p, bound), brute_domain(state, p, bound), (state, p, bound))

    def test_domain_closed_cap_and_absent_branch(self):
        empty = (), frozenset(), frozenset()
        self.assertEqual(Check.domain(empty, 5, 25), [0, 1, 2])
        self.assertEqual(Check.domain(empty, 5, 24), [0, 1])
        self.assertEqual(Check.domain(((), frozenset(), frozenset({5})), 5, 25), [1, 2])
        self.assertEqual(Check.domain((((5, 1),), frozenset(), frozenset()), 13, 2535), [0, 2])
        self.assertEqual(Check.child(empty, 5, 0), ((), frozenset({5}), frozenset()))
        self.assertEqual(Check.child(((), frozenset(), frozenset({5})), 5, 2),
                         (((5, 2),), frozenset(), frozenset()))

    def test_missing_wrong_boolean_reordered_duplicate_and_extra_edges(self):
        q = query(digits=2)
        edges = [[0, ['open']], [1, ['open']], [2, ['open']]]
        p = certificate(q, ['split', 5, edges])
        self.assertEqual(Check.check(q, p)['results'], {'audit': 'OPEN'})
        for altered in (edges[1:], edges[::-1], [edges[0], edges[1], edges[1]],
                        [*edges, [3, ['open']]], [[False, ['open']], *edges[1:]]):
            with self.subTest(altered=altered), self.assertRaisesRegex(ValueError, 'coverage|wrong exponent'):
                Check.check(q, certificate(q, ['split', 5, altered]))
        # An earlier OPEN child must not hide an invalid later subtree.
        with self.assertRaisesRegex(ValueError, 'malformed split'):
            Check.check(q, certificate(q, ['split', 5, [*edges[:2], [2, ['unknown']]]]))

    def test_empty_domain_requires_an_actual_conflict(self):
        closed = query([(3, 2)], [13])
        self.assertEqual(Check.check(closed, certificate(closed, ['split', 5, []]))['results'],
                         {'audit': 'PROVED'})
        live = query([(3, 2)])
        with self.assertRaisesRegex(ValueError, 'incomplete exponent coverage'):
            Check.check(live, certificate(live, ['split', 5, []]))
        with self.assertRaisesRegex(ValueError, 'axis already assigned'):
            Check.check(closed, certificate(closed, ['split', 13, []]))

    def test_search_budget_preserves_all_siblings(self):
        q = query([(3, 2)])
        for learn in (False, True):
            for budget in (1, 2, 3, 4, 8):
                with self.subTest(learn=learn, budget=budget):
                    p, metrics = Search.discover(q, rough=2, depth=10, limit=budget, learn=learn)
                    result = Check.check(q, p)
                    self.assertEqual(metrics['nodes'], result['proof_nodes'])
                    self.assertLessEqual(metrics['nodes'], budget)
                    if budget <= 2:
                        self.assertEqual(p['trees']['audit'], ['open'])
                    if budget == 3:
                        split = p['trees']['audit']
                        self.assertEqual(split[:2], ['split', 13])
                        self.assertEqual([e for e, _ in split[2]], [1, 2])
                        self.assertEqual(split[2][0][1], ['open'])
                        self.assertEqual(split[2][1][1][0], 'use')
                        self.assertEqual(result['results'], {'audit': 'OPEN'})


    def test_search_emits_checkable_certificate_at_lemma_shape_cap(self):
        # Isolate the producer's representation boundary from actual OPN
        # abundancy, which can prune a long exact-row list before expansion.
        rows = [(p, 2) for p in range(7, 500, 2) if factor(p) == {p: 1}][:Check.MAX_DEPTH]
        q = query(rows, present=[5], digits=600)

        def simulated_floor(rows, ban, present, bound, rough):
            return ('atom-size' if len(rows) > Check.MAX_DEPTH else None), 1, 1

        with patch.object(Search, 'floor', side_effect=simulated_floor), \
             patch.object(Search, 'domain', return_value=[2]), \
             patch.object(Check, 'domain', return_value=[2]):
            p, _ = Search.discover(q, rough=2, depth=1, limit=3, learn=False)
            self.assertEqual(Check.check(q, p)['results'], {'audit': 'OPEN'})
        self.assertFalse(p['lemmas'])
        self.assertEqual(p['trees']['audit'], ['split', 5, [[2, ['open']]]])


class IntegrityTests(unittest.TestCase):
    def test_seed_and_scope_binding(self):
        q = query([(3, 2)], [13])
        p = certificate(q, ['use', 0], [q['scopes']['audit']])
        self.assertEqual(Check.check(q, p)['results'], {'audit': 'PROVED'})
        self.assertEqual(Check.identity(dict(reversed(list(q.items())))), p['query_sha256'])
        for changed in (query([(3, 2)], [13], digits=5), query([(3, 2)]),
                        query([(3, 2)], [13], [5]), dict(q, registry={'extra': []}),
                        dict(q, scopes={'renamed': q['scopes']['audit']})):
            with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, 'seed binding mismatch'):
                Check.check(changed, p)
        for bad_trees in ({}, dict(p['trees'], extra=['open'])):
            with self.assertRaisesRegex(ValueError, 'missing or extra scoped tree'):
                Check.check(q, dict(p, trees=bad_trees))
        changed = query([(3, 2)])
        # Rehashing the tampered query cannot make the previously learned lemma implied.
        with self.assertRaisesRegex(ValueError, 'not implied'):
            Check.check(changed, dict(p, query_sha256=Check.identity(changed)))

    def test_checker_recomputes_lemma_and_authenticates_primes(self):
        q = query()
        unproved = certificate(q, ['use', 0], [q['scopes']['audit']])
        with self.assertRaisesRegex(ValueError, 'unproved local conflict lemma'):
            Check.check(q, unproved)
        for bad_prime in (2, 9, 341550071728321, 2**64 + 13, True, '13'):
            for data in (query([(bad_prime, 2)]), query(ban=[bad_prime]), query(present=[bad_prime])):
                with self.subTest(data=data), self.assertRaisesRegex(ValueError, 'invalid prime|unproved prime'):
                    Check.check(data, certificate(data, ['open']))
        for rows in ([(3, 1)], [(5, 3)], [(5, 1), (13, 1)], [(3, 2), (3, 4)], [(5, 2), (3, 2)]):
            bad = query(rows)
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                Check.check(bad, certificate(bad, ['open']))
        closed = query([(3, 2)], [13])
        for bad_index in (False, -1, 1):
            proof = certificate(closed, ['use', bad_index], [closed['scopes']['audit']])
            with self.assertRaisesRegex(ValueError, 'invalid integer'):
                Check.check(closed, proof)

    def test_load_rejects_duplicate_nested_keys(self):
        raw = b'{"scopes":{"audit":{"rows":[],"rows":[[3,2]]}}}'
        fake_path = SimpleNamespace(stat=lambda: SimpleNamespace(st_size=len(raw)), read_bytes=lambda: raw)
        with self.assertRaisesRegex(ValueError, 'duplicate object key'):
            Check.load(fake_path)


if __name__ == '__main__':
    unittest.main()
