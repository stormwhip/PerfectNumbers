"""Tests for the research-only conditional discovery engine."""

import json
import unittest

if __package__:
    from .Discovery import discover
else:
    from Discovery import discover


def row(returns, *, ident="toy", status="OPEN", fixed=(), banned=()):
    return {"id": ident, "key": [19, 30], "status": status, "scope": "obligation",
            "source": "demo.json", "path": "demo.json",
            "arithmetic": {"required_returns": returns, "fixed_rows": fixed, "banned_primes": banned,
                           "unpaid_multiplier_cap": "1"}}


def by_family(output):
    return {candidate["family"]: candidate for candidate in output["candidates"]}


def value_at(n, p):
    value = 0
    while n % p == 0:
        n //= p
        value += 1
    return value


class DiscoveryTests(unittest.TestCase):
    def verify_witness(self, candidate):
        witness = candidate["counterexample"]
        q, a, n = (witness[k] for k in ("supplier_prime", "exponent", "count"))
        self.assertGreater(a, 0)
        self.assertEqual(a % 2, 0)
        self.assertEqual(n, a + 1)
        self.assertNotIn(q, candidate["excluded_supplier_primes"])
        self.assertFalse(any(q % d == 0 for d in range(2, q)))
        sigma = sum(q**i for i in range(n))  # independent oracle on the small test boxes
        vals = []
        for r, gap in candidate["required_returns"]:
            val = value_at(sigma, r)
            self.assertGreaterEqual(val, gap)
            vals.append([r, val])
        self.assertEqual(witness["valuations"], vals)
        self.assertEqual(witness["scope"], "arithmetic_relaxation_only")

    def test_exhaustive_matches_independent_oracle(self):
        output = discover([row([[7, 1], [3, 2]], fixed=[[13, 4]], banned=[23])],
                          exhaustive_limit=37, exhaustive_exponent_limit=32, random_trials=0,
                          targeted_trials=0)
        families = by_family(output)
        primes = (3, 5, 7, 11, 17, 29, 31, 37)
        trial_pairs = [(q, a) for q in primes for a in range(2, 33, 2)]
        satisfying = [(q, a) for q, a in trial_pairs if sum(q**i for i in range(a + 1)) % 63 == 0]
        self.assertTrue(satisfying)
        for family in families.values():
            report = family["search"]["exhaustive"]
            self.assertEqual(report["tested_pairs"], len(trial_pairs))
            self.assertEqual(report["joint_satisfying_pairs"], len(satisfying))
            self.assertTrue(report["complete_for_configured_box"])
            self.assertFalse(family["pruning_authorized"])
        proved = families["odd_order_or_self_hits"]
        self.assertEqual(proved["lifecycle"]["status"], "proved_conditionally")
        self.assertEqual(proved["search"]["exhaustive"]["violations"], 0)
        self.assertIn("not implied", proved["antecedent"])
        for name in ("odd_order_only_hits", "return_prime_powers_divide_count"):
            candidate = families[name]
            self.assertEqual(candidate["lifecycle"]["status"], "falsified")
            self.assertEqual(candidate["counterexample"]["phase"], "exhaustive")
            self.verify_witness(candidate)

    def test_targeted_can_exceed_box_and_refute_common_hit(self):
        output = discover([row([[5, 1], [3, 1]])], exhaustive_limit=31, exhaustive_exponent_limit=2,
                          random_trials=0, random_prime_limit=31, targeted_trials=20, seed=2718)
        families = by_family(output)
        candidate = families["common_hit_across_receivers"]
        self.assertEqual(candidate["search"]["exhaustive"]["joint_satisfying_pairs"], 0)
        self.assertEqual(candidate["lifecycle"]["status"], "falsified")
        self.assertEqual(candidate["counterexample"]["phase"], "targeted")
        self.assertGreater(candidate["counterexample"]["exponent"], 2)
        self.verify_witness(candidate)
        self.assertEqual(candidate["conclusion"]["clauses"][0]["hit_product"], 1)

    def test_targeted_nontrivial_order_lifts_exactly(self):
        # q=3 has order 3 mod 13; 3**3-1=26 has 13-valuation exactly 1.
        lifted = by_family(discover([row([[13, 3]])], exhaustive_limit=0, random_trials=0,
                                    random_prime_limit=3, targeted_trials=1))
        candidate = lifted["return_prime_powers_divide_count"]
        self.assertEqual(candidate["counterexample"]["count"], 3 * 13**2)
        self.assertEqual(candidate["counterexample"]["valuations"], [[13, 3]])
        self.verify_witness(candidate)

    def test_large_gap_with_exceptional_initial_valuation(self):
        # q=67 has order 3 modulo 7, but 67**3 - 1 has 7-valuation 2.
        # Excluding every other candidate makes the high-gap targeted witness exact.
        gap = 500
        output = discover([row([[7, gap], [3, 2]], banned=range(3, 67, 2))],
                          exhaustive_limit=0, random_trials=0, random_prime_limit=67, targeted_trials=1)
        candidate = by_family(output)["return_prime_powers_divide_count"]
        witness = candidate["counterexample"]
        self.assertEqual(witness["supplier_prime"], 67)
        self.assertEqual(witness["count"], 9 * 7**(gap - 2))
        self.assertEqual(witness["valuations"], [[3, 2], [7, gap]])
        # Independently check cancellation and exactness modulo (q-1)*r**k.
        for r, k in witness["valuations"]:
            modulus = 66 * r**k
            self.assertEqual(pow(67, witness["count"], modulus), 1)
            self.assertNotEqual(pow(67, witness["count"], modulus * r), 1)

    def test_random_is_seeded_and_order_independent(self):
        rows = [row([[3, 1]], ident="A"), row([[7, 1], [5, 1]], ident="B"),
                row([], ident="C"), row([[3, 1]], ident="D", status="CLOSED")]
        options = dict(exhaustive_limit=0, random_trials=500, random_prime_limit=37,
                       targeted_trials=0, seed=836)
        output = discover(rows, **options)
        self.assertEqual(output, discover(iter(reversed(rows)), **options))
        self.assertEqual(json.loads(json.dumps(output, sort_keys=True)), output)
        self.assertEqual(output["summary"]["open_rows"], 3)
        self.assertEqual(output["summary"]["rows_with_required_returns"], 2)
        self.assertEqual(output["summary"]["open_rows_without_required_returns"], 1)
        family = output["candidates"][1]
        self.assertEqual(family["search"]["seeded_random"]["tested_pairs"], 500)
        self.assertEqual(family["counterexample"]["phase"], "seeded_random")
        self.verify_witness(family)

    def test_content_ids_survive_insertion_and_profiles_deduplicate(self):
        original = row([[7, 1], [3, 2]], ident="B")
        inserted = row([[3, 2], [7, 1]], ident="A")
        options = dict(exhaustive_limit=0, random_trials=0, targeted_trials=0)
        before = discover([original], **options)
        after = discover([inserted, original], **options)
        self.assertEqual(before["candidates"], [c for c in after["candidates"] if c["frontier"]["id"] == "B"])
        self.assertEqual(after["summary"]["archetype_counts"],
                         {"distinct_return_vectors": 1, "distinct_search_profiles": 1, "distinct_families": 4})

    def test_no_probe_and_vacuous_probe_are_distinguished(self):
        sample = [row([[3, 3], [5, 3]], banned=[5, 7])]
        options = dict(exhaustive_exponent_limit=2, random_trials=0, targeted_trials=0)
        not_tested = by_family(discover(sample, exhaustive_limit=0, **options))["odd_order_only_hits"]
        surviving = by_family(discover(sample, exhaustive_limit=7, **options))["odd_order_only_hits"]
        self.assertEqual(not_tested["lifecycle"]["status"], "untested")
        self.assertEqual(surviving["lifecycle"]["status"], "survived_bounded_search")
        self.assertFalse(surviving["lifecycle"]["joint_antecedent_observed"])
        self.assertIsNone(surviving["counterexample"])

    def test_invalid_inputs_are_not_silently_accepted(self):
        with self.assertRaises(ValueError):
            discover([row([[2, 1]])])
        with self.assertRaises(ValueError):
            discover([], random_trials=-1)


if __name__ == "__main__":
    unittest.main()
