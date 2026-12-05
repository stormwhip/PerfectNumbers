from itertools import product
from math import prod
import random
import unittest

from ExactChoices import support


class ExactChoicesTests(unittest.TestCase):
    def test_two_marginals_do_not_imply_joint_support(self):
        groups = [[((0, 0), 0, 1), ((1, 1), 0, 1)], [((1, 0), 0, 1), ((0, 1), 0, 1)]]
        for axis in range(2):
            projected = [[((v[axis],), e, m) for v, e, m in g] for g in groups]
            self.assertEqual(support(projected, (1,), 0, 1)['minimum'], 1)
        self.assertIsNone(support(groups, (1, 1), 0, 1)['minimum'])
        self.assertIsNone(support(groups, (1, 1), 0, 1, max_states=1))

    def test_exact_boundary_and_negative_returns(self):
        groups = [[((4,), 0, 2), ((-1,), 0, 1)], [((-3,), 1, 3)]]
        self.assertEqual(support(groups, (1,), 1, 6)['option_minima'], [[6, None], [6]])
        self.assertIsNone(support(groups, (1,), 1, 5)['minimum'])
        self.assertIsNone(support(groups, (1,), 0, 6)['minimum'])

    def test_matches_cartesian_oracle(self):
        rng = random.Random(42)
        for _ in range(100):
            groups = [[((rng.randint(-2, 2), rng.randint(-2, 2)), rng.randrange(2), rng.randint(1, 7))
                       for _ in range(rng.randrange(1, 4))] for _ in range(rng.randrange(1, 6))]
            cap, euler, target = rng.randint(1, 100), rng.randrange(2), (rng.randint(-3, 3), rng.randint(-3, 3))
            best = None
            chosen = [[None]*len(g) for g in groups]
            for ids in product(*(range(len(g)) for g in groups)):
                cols = [groups[i][j] for i, j in enumerate(ids)]
                cost = prod(m for v, e, m in cols)
                if (sum(e for v, e, m in cols) != euler or cost > cap
                        or tuple(sum(v[k] for v, e, m in cols) for k in range(2)) != target):
                    continue
                best = cost if best is None else min(best, cost)
                for i, j in enumerate(ids):
                    chosen[i][j] = cost if chosen[i][j] is None else min(chosen[i][j], cost)
            result = support(groups, target, euler, cap)
            self.assertEqual((result['minimum'], result['option_minima']), (best, chosen))


if __name__ == '__main__':
    unittest.main()
