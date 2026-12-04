"""Trial-factor oracles, provenance/CRT regressions and certificate mutations."""
from collections import Counter
from copy import deepcopy
from itertools import combinations, product
from math import gcd, lcm, prod
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import Kernel
from Arithmetic import basic, floor as stock_floor, kernel_floor
from Check import load
from Replay import check
from TestIndependent import factor, random_states, completion_min


def legendre(a, p):
    return 0 if a % p == 0 else 1 if a % p in {i*i % p for i in range(1, p)} else -1


class AtomTests(unittest.TestCase):
    def test_jacobi_exhaustive(self):
        for k in range(1, 270, 2):
            fs = factor(k)
            for p in range(2, 45):
                self.assertEqual(Kernel.jacobi(p, k), prod(legendre(p, r)**e for r, e in fs.items()))

    def test_even_and_ramified_index_regressions(self):
        self.assertEqual(Kernel.cyclotomic(5, 2), ((2, 6),))
        self.assertEqual(Kernel.scan(3, ((5, 2),), 2), (3, 1, 1, 0, 0))
        self.assertEqual(Kernel.jacobi(5, 3), -1)
        self.assertNotEqual(3 % 4, 1)
        self.assertEqual(Kernel.cyclotomic(7, 3), ((3, 57),))
        counts, basis = Kernel.atoms(((7, 2),), frozenset(), 2, 57)
        self.assertEqual(counts, {3: 1})
        self.assertEqual(basis, [(19, 1, ((7, 3),))])

    def test_constant_duplicates_and_independence(self):
        # 31 is a real common factor: ord_31(5)=3 and ord_31(7)=15.
        origins = ((5, 3), (7, 15), (7, 15))
        self.assertEqual(Kernel.characters(origins, 31, 120), (7,))
        # 13 is a real common factor: ord_13(3)=ord_13(61)=ord_13(107)=3.
        provenance = ((3, 3), (61, 3), (107, 3))
        ks = (13+24*t for t in range(61*107))
        census = Counter((Kernel.jacobi(61, k), Kernel.jacobi(107, k)) for k in ks if gcd(k, 61*107) == 1)
        self.assertEqual(census, dict.fromkeys(product((-1, 1), repeat=2), 60*106//4))
        self.assertEqual(Kernel.characters(provenance, 13, 24), (61, 107))
        self.assertEqual(Kernel.scan(13, provenance, 2)[0], 13)
        # Zero symbol on a non-unit is a rejection, not one of two signs.
        self.assertEqual(Kernel.jacobi(61, 61), 0)

    def test_exact_small_cyclotomic_atoms(self):
        cases = [(p, e) for p in (3, 5, 7, 11, 13, 17) for e in (2, 4, 6)]
        states = [(row,) for row in cases] + [(a, b) for a, b in combinations(cases, 2) if a[0] != b[0]]
        states.extend(((q, 1), r) for q in (5, 13, 17) for r in cases if q != r[0])
        checked = 0
        for rows in map(lambda rows: tuple(sorted(rows)), states):
            bans, present = frozenset(), frozenset()
            why, _, d = basic(rows, bans, present, 10**100)
            if why:
                continue
            for rough in (2, 13, 17):
                _, atoms = Kernel.atoms(rows, present, rough, d)
                for a, _, prov in atoms:
                    p0, i0 = prov[0]
                    known = factor(dict(Kernel.cyclotomic(p0, i0))[i0])
                    fs = {}
                    x = a
                    for r in known:
                        x, power = Kernel.remove(x, r)
                        if power:
                            fs[r] = power
                    self.assertEqual(x, 1)
                    order = lcm(*(i for _, i in prov))
                    for r in fs:
                        self.assertEqual((r-1) % lcm(2, order), 0)
                        for p, i in prov:
                            self.assertEqual(next(j for j in range(1, i+1) if pow(p, j, r) == 1), i)
                            if i % 2:
                                self.assertEqual(pow(p, (r-1)//2, r), 1)
                    k = prod(r for r, m in fs.items() if m % 2)
                    if k > 1:
                        for checks in (0, 1, 32):
                            found = Kernel.scan(a, prov, rough, checks=checks)[0]
                            self.assertLessEqual(found, k)
                            self.assertGreaterEqual(found, kernel_floor(a, order, rough, attempts=checks))
                        checked += 1
        self.assertGreater(checked, 400)

    def test_floor_differential_and_completion(self):
        for state, _, rough, digits in random_states(750):
            bound = 10**digits
            stock = stock_floor(*state, bound, rough)[:2]
            self.assertEqual(stock, Kernel.floor(*state, bound, rough, qr=False)[:2])
            why, new, _ = Kernel.floor(*state, bound, rough)
            self.assertGreaterEqual(new, stock[1])
            limit = completion_min(state)
            if limit is not None:
                self.assertLessEqual(new, limit)
                self.assertTrue(why is None or limit > bound)

    def test_frozen_census_and_mutations(self):
        query = load(Kernel.HERE / 'Query.json')
        proof = load(Kernel.HERE / 'qr.json')
        report = check(query, proof)
        self.assertTrue(all(row['status'] == 'OPEN' for row in report.values()))
        key = '13x6.f4'
        for mutation in ('root floor', 'missing child', 'outcome', 'query'):
            tampered, q = deepcopy(proof), deepcopy(query)
            rec = tampered['rows'][key]
            if mutation == 'root floor':
                rec['root'][1] += '0'
            elif mutation == 'missing child':
                rec['children'].pop()
            elif mutation == 'outcome':
                child = next(row for row in rec['children'] if row[1] == 'OPEN')
                child[1] = 'atom-size'
            else:
                q['scopes'][key]['ban'].pop()
            with self.assertRaises(ValueError, msg=mutation):
                check(q, tampered)


if __name__ == '__main__':
    unittest.main()
