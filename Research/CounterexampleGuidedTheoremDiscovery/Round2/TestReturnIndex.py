"""Small exhaustive arithmetic oracle for the finite price tables."""
from itertools import product
from math import gcd, prod
import unittest

from ReturnIndex import caps_for_target, is_prime_64, partition


class ReturnIndexTests(unittest.TestCase):
    def test_64bit_primes(self):
        self.assertTrue(is_prime_64(854308671269))
        self.assertFalse(is_prime_64(341550071728321))
        self.assertFalse(is_prime_64(3825123056546413051))
        self.assertFalse(is_prime_64(2**64+13))
        for p in range(1000):
            self.assertEqual(is_prime_64(p), p > 1 and all(p % d for d in range(2, p)))

    def test_bounded_price_against_materialized_geometric_sums(self):
        p, cap, banned = 31, 10**18, {3, 7}
        table = caps_for_target(p, 4, cap, banned, fixed_for_output={p, 17}, output_cap=cap)
        prices, (out, joint), orders, _ = table
        self.assertEqual(orders, [3, 5, 15])
        valid = 0
        actual_orders = set()
        for q in range(5, 305, 2):
            if not is_prime_64(q) or q in banned or q == p:
                continue
            for h in range(2, 26, 2):
                if q**h > cap:
                    break
                s = (q**(h+1)-1)//(q-1)
                k = 0
                while s % p == 0:
                    k += 1
                    s //= p
                if not 1 <= k <= 4:
                    continue
                while s % 17 == 0:
                    s //= 17
                self.assertLessEqual(prices[k], q**h)
                self.assertLessEqual(out[k], s)
                self.assertLessEqual(joint[k], q**h*s)
                actual_orders.add(next(d for d in range(1, p) if pow(q, d, p) == 1))
                valid += 1
        self.assertGreater(valid, 0)
        self.assertIn(15, actual_orders)

    def test_resource_limit_is_unknown(self):
        self.assertIsNone(caps_for_target(31, 2, 10**10, root_budget=0))
        self.assertIsNone(caps_for_target(7, 2, 10**15))  # index LTE cannot be ignored

    def test_dp_equals_finite_brute_force(self):
        for cap, demand in product((1, 100, 10**9), range(1, 10)):
            prices = [None]+[None if j % 4 == 0 else (j+1)**2 for j in range(1, demand+1)]
            def brute(n):
                if n == 0:
                    yield 1
                for j in range(1, n+1):
                    if prices[j] is not None:
                        yield from (prices[j]*v for v in brute(n-j))
            self.assertEqual(partition(prices, demand, cap),
                             min((v for v in brute(demand) if v <= cap), default=None))


if __name__ == '__main__':
    unittest.main()
