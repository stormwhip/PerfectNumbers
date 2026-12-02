"""Self-contained positive, adversarial and optional engine differential tests."""
from __future__ import annotations

import argparse
from fractions import Fraction
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import BigPrime
import FactorIndex
import Frontier
import History
import Run
import Verify

ENGINE = None


def seed(*rows, digits=3):
    return "\n".join(["V22SEED1", f"bound {digits}", *rows, ""])


def cert(*rows):
    return "\n".join(["V22CERT1", *rows, ""])


class VerifierTests(unittest.TestCase):
    def invalid(self, s, *rows):
        with self.assertRaises(ValueError):
            Verify.verify(s, cert(*rows))

    def test_affine_divisor_boxes(self):
        from random import Random
        from math import gcd, isqrt
        a = Verify._local_checker('LTEReserve')._affine
        rng = Random(20261202)
        for _ in range(500):
            p = rng.choice((3,5,7)); m = 4*p**rng.randrange(4)
            r, deeper = m//2-1, m*p//2-1
            z = (r+m*rng.randrange(1,800))*rng.randrange(1,800)
            if gcd(z, m*p) != 1:
                continue
            lo, hi = 5, min(z, 5+200*m)
            f = {q for d in range(1,isqrt(z)+1) if z%d == 0 for q in (d,z//d)
                 if lo <= q <= hi and q%m == r and q%(m*p) != deeper}
            self.assertEqual(set(a.divisors(z,m,r,lo,hi,p,deeper,[0]*4)), f)
            slope, offset, count = rng.randrange(-500,500), rng.randrange(-500,500), rng.randrange(50)
            self.assertEqual(a.floor_sum(count,m,slope,offset), sum((slope*i+offset)//m for i in range(count)))

    def test_scaled_linear_and_reserve(self):
        r = Verify._local_checker("LTEReserve")
        # Equality must not close, and a squared internal base cannot be
        # the linear Euler component. All these pure arithmetic inputs use p=3.
        one = Fraction(1)
        for w, f, g, H, D, viable in ((1,2,1,1,5,True), (2,2,1,1,17,False),
                                     (2,2,1,1,25,False), (2,2,2,5,19,False), (2,2,1,5,1,True)):
            self.assertEqual(r._scaled_linear_possible(3, g, H, D, [D], {3}, w, f, one, one), viable)
        registry, _ = BigPrime._historical_q46(HERE.parent / "Night2400/C11/DeepLeaves.json.gz")
        q = Frontier.open_queries()
        for name in ("19x46.q10.f2.h300", "19x46.q10.f4.h290"):
            s = q[name].seed(registry=registry)
            self.assertTrue(Verify.verify(s, cert("lte-reserve 23 9 9"), registry=registry))
            for bad in ("lte-supply 23 9 1", "lte-reserve 3 9 9", "lte-reserve 23 9 1"):
                with self.assertRaises(ValueError):
                    Verify.verify(s, cert(bad), registry=registry)
        with self.assertRaises(ValueError):
            Verify.verify(q["19x46.q10.f2.h298"].seed(registry=registry), cert("lte-reserve 23 9 9"), registry=registry)
        full = q["19x46.q10.f4.h288"].seed(registry=registry)
        with self.assertRaises(ValueError):
            Verify.verify(full, cert("lte-reserve 23 9 9"), registry=registry)
        self.assertTrue(Verify.verify(full, cert("lte-reserve-full 23 9 9"), registry=registry))
        ext = q["19x46.q10.f2.h298"].seed(registry=registry)
        self.assertTrue(Verify.verify(ext, cert("lte-reserve-return 23 9 9"), registry=registry))
        parity = q["19x46.q10.f2.h294"].seed(registry=registry)
        self.assertTrue(Verify.verify(parity, cert("lte-reserve-parity 23 9 9"), registry=registry))
        with self.assertRaises(ValueError):
            Verify.verify(parity, cert("lte-reserve-return 23 9 9"), registry=registry)
        with self.assertRaises(ValueError):
            Verify.verify(q["19x46.q10.f2.h292"].seed(registry=registry), cert("lte-reserve-parity 23 9 9"), registry=registry)

    def test_road_reduced_three_partition(self):
        base = Frontier.open_queries()["3x12.B"].seed()
        tree = cert("road-reduced-three 89", *(["open"] * 16))
        result = Verify.verify_summary(base, tree)
        self.assertEqual(len(result.open_queries), 16)
        self.assertEqual(result.open_queries[-1].present, {83})
        self.assertEqual(result.open_queries[0].present, {5})
        if ENGINE:
            parking = HERE.parents[1] / ".v22-local"
            parking.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory(dir=parking) as directory:
                inp, out = Path(directory)/"Seed.txt", Path(directory)/"Tree.txt"
                inp.write_text(base, encoding="ascii")
                run = subprocess.run([str(ENGINE), str(inp), str(out), "--nodes", "17",
                                      "--road-reduced-three", "89"], capture_output=True, text=True, timeout=10)
                self.assertEqual(run.returncode, 3, run.stderr)
                self.assertEqual(out.read_text(encoding="ascii"), tree)
                first = Run.seed_text(2400, result.open_queries[-1])
                inp.write_text(first, encoding="ascii")
                run = subprocess.run([str(ENGINE), str(inp), str(out), "--nodes", "1",
                                      "--reduced-three-witness"], capture_output=True, text=True, timeout=10)
                self.assertEqual(run.returncode, 3, run.stderr)
                self.assertFalse(Verify.verify(first, out.read_text(encoding="ascii")))
        # The witness is a coverage operation, never a self-contained closure.
        self.invalid(base, "road-reduced-three 89", *(["open"] * 15))
        self.invalid(base, "reduced-three")
        self.invalid(seed("exact 3 12"), "reduced-three")

    def test_split_parity_strict(self):
        registry, _ = BigPrime._historical_q46(HERE.parent / "Night2400/C11/DeepLeaves.json.gz")
        s = Frontier.open_queries()["19x46.q10.f2.h292"].seed(registry=registry)
        self.assertTrue(Verify.verify(s, cert("lte-reserve-split 23 9 9 736651 3 3 127163 17958013"), registry=registry))
        for form in ("736651 3 3 3 17958013",
                     "736651 2 3 127163 17958013", "736651 3 3 9 17958013",
                     "736651 3 3 127163 17958017", "100000001 3 3 127163 17958013"):
            with self.subTest(form=form), self.assertRaises(ValueError):
                Verify.verify(s, cert("lte-reserve-split 23 9 9 " + form), registry=registry)

    def test_pinned_archive_scope_not_portable(self):
        wrong = seed("exact 11 4", "exact 3221 216", "ban 7", "ban 19", digits=2400)
        for op in ("fiber-214", "fiber-212", "fiber-210", "fiber-172", "lattice-210", "lattice-212"):
            with self.assertRaises(ValueError):
                Verify.verify_summary(wrong, cert(op))

    def test_splice_and_depth_cap(self):
        base = seed("present 7", digits=2)
        tree = cert("split 7", "open")
        # The helper need not know mathematical validity; it must enforce exact
        # open offsets and preserve untouched bytes on a no-op.
        spelling = "V22CERT1\nopen "
        self.assertIs(Run.splice_open_rows(spelling, spelling.splitlines(), {}), spelling)
        old = cert("open", "open", "open", "open", "open")
        self.assertEqual(Run.splice_open_rows(old, old.splitlines(), {5:["tail"],1:["first","a"],3:["mid"]}),
                         cert("first", "a", "open", "mid", "open", "tail"))
        with self.assertRaises(ValueError):
            Run.splice_open_rows(tree, tree.splitlines(), {1:["size"]})
        # At bound 100 the only exponent for known ordinary-capable 7 is 2.
        self.assertFalse(Verify.verify_summary(base, tree, depth_limit=1).proved)
        for order in ("dfs", "headroom"):
            selector = Run.OpenQueue(1, order, 100)
            s = Verify.verify_summary(base, tree, collect_open=False, open_selector=selector)
            expected = Verify.verify_summary(base, tree)
            self.assertEqual(selector.chosen(), list(zip(expected.open_lines, expected.open_depths, expected.open_queries)))
            self.assertEqual(s.open_queries, ())
            self.assertEqual(s.open_members, expected.open_members)
        with self.assertRaises(ValueError):
            Verify.verify_summary(base, tree, depth_limit=0)
        self.assertEqual(Run.without_lte_supply(["--adaptive", "--lte-supply", "--lte-supply-witness",
                                                "23", "2", "1", "--joint-lte"]), ["--adaptive", "--joint-lte"])

    def test_resume_heavy_leaves_transaction(self):
        counts = {"lte-supply": 15, "rough-blocks": 16}
        with self.subTest("one exhausted rule prevents any change"):
            before = counts.copy()
            self.assertEqual(Run.reserve_heavy_leaves(counts, {"lte-supply": 1, "rough-blocks": 1}), ["rough-blocks"])
            self.assertEqual(counts, before)
        self.assertEqual(Run.reserve_heavy_leaves(counts, {"lte-supply": 1, "price": 100}), [])
        self.assertEqual(counts["lte-supply"], 16)
        self.assertEqual(Run.reserve_heavy_leaves(counts, {"lte-supply": 1}), ["lte-supply"])

    def test_untrusted_derived_quantities(self):
        s = seed("exact 3 2")
        for node in ("size", "over", "conflict", "ln_M_floor 99999999999", "deficit 3 2", "road 3 2"):
            self.invalid(s, node)
        self.assertFalse(Verify.verify(s, cert("open")))
        self.invalid(s + "ln_M_floor 9999\n", "open")
        self.invalid(s, "open", "open")
        self.invalid(s, "open 0")

    def test_prime_exponent_validation(self):
        for bad in ("exact 9 4", "exact 7 1", "exact 5 3", "exact 5 0", "exact 05 2",
                    "present 341", "ban 2", "present 341550071728321", "present 18446744073709551617"):
            self.invalid(seed(bad), "open")
        self.invalid(seed("exact 5 5", "exact 13 9"), "open")
        self.invalid(seed("exact 5 4", "present 5"), "open")
        self.invalid(seed("exact 5 4", "exact 5 4"), "open")
        self.assertFalse(Verify.verify(seed("exact 5 9"), cert("open")))

    def test_branch_coverage_and_euler_tail(self):
        s = seed("present 5", digits=4)
        expected = [1, 2, 4, 5]
        r = Verify.verify_summary(s, cert("split 5", *("open" for _ in expected)))
        self.assertEqual([q.exact[0][1] for q in r.open_queries], expected)
        self.assertEqual(r.open_lines, (2, 3, 4, 5))
        self.assertEqual(r.open_depths, (1, 1, 1, 1))
        self.invalid(s, "split 5", "open", "open", "open")
        self.invalid(s, "split 5", *("open" for _ in range(5)))
        self.invalid(seed(), "split 5")
        # The forced p is already paid in D: 13 divides sigma(3^2), use 13^2
        # total, not 13^3. Both e=1 and e=2 are below 10^4.
        r = Verify.verify_summary(seed("exact 3 2", digits=4), cert("split 13", "open", "open"))
        self.assertEqual([dict(q.exact)[13] for q in r.open_queries], [1, 2])

    def test_overlap_and_sources(self):
        s = seed("exact 3 2")
        self.invalid(s, "size 13 13")
        self.invalid(s, "size 17")
        self.invalid(s, "price 2 13 13")
        self.invalid(s, "price 2 17")
        self.invalid(s, "price 2 13")
        self.assertTrue(Verify.verify(seed("exact 3 2", "ban 7"), cert("price 2 13")))
        # Both distinct sigma rows supply factor 3; capacity 1 is exceeded
        # for the normalized input below by a genuinely forbidden divisor.
        self.assertTrue(Verify.verify(seed("exact 5 2", "exact 11 2", "ban 7"), cert("conflict")))

    def test_road_partition(self):
        s = seed(digits=1)
        r = Verify.verify_summary(s, cert("road 5 2", "open"))
        self.assertEqual(r.open_queries[0].present, frozenset({3}))
        self.invalid(s, "road 5 2")
        self.invalid(s, "road 5 2", "open", "open")
        r = Verify.verify_summary(s, cert("road 7 2", "open", "open"))
        self.assertEqual(r.open_queries[1].present, frozenset({5}))
        self.assertEqual(r.open_queries[1].ban, frozenset({3}))

    def test_knapsack_and_directed_arithmetic(self):
        self.assertTrue(Verify.verify(seed("ban 3", "ban 5", digits=2), cert("knapsack 3 2 19")))
        self.invalid(seed(digits=1), "knapsack 3 2 19")
        self.invalid(seed(digits=1), "knapsack 7 2 3")
        from decimal import Decimal, localcontext
        with localcontext() as ctx:
            ctx.prec = 90
            for n, d in ((2, 1), (4, 3), (10**80+1, 10**80), (999983, 999982), (10**200, 3)):
                l, u = Verify._log_bounds(n, d)
                target = (Decimal(n) / Decimal(d)).ln() * Verify.LOG_SCALE
                self.assertLessEqual(l, target)
                self.assertGreaterEqual(u, target)

    def test_forest_graph_and_coverage(self):
        s = seed("exact 3 2")
        self.assertTrue(Verify.verify(s, cert("forest 2 2 1 13 7 13")))
        self.invalid(s, "forest 2 2 1 13")
        self.invalid(s, "forest 2 2 1 13 7 11 11 7")
        self.invalid(s, "forest 2 2 1 13 7 13 7 13")
        self.invalid(s, "forest 2 2 1 13 3 13")
        self.invalid(s, "forest 2 2 1 13 49 13")
        self.invalid(s, "forest 0 2 1 13 7 13")

    def test_blocks_and_unary_propagation(self):
        s = seed("exact 3 8", digits=8)
        self.assertTrue(Verify.verify(s, cert("blocks 200")))
        self.invalid(s, "price 200")
        self.invalid(s, "blocks 1")
        self.invalid(s, "blocks 200001")
        self.invalid(s, "blocks 2", "open")
        b = seed("present 5", "present 7", "present 11", "present 13", digits=10)
        z = Verify.verify_summary(b, cert("ban-abund 3 5 7 11 13", "open"))
        self.assertEqual(z.open_queries[0].ban, frozenset({3}))
        self.invalid(b, "ban-abund 3 5 7 11 13")
        self.invalid(b, "ban-abund 3 3 5 7 11 13", "open")
        self.assertTrue(Verify.verify(b + "present 3\n", cert("minover 3 5 7 11 13")))
        r = Verify.verify_summary(b, cert("support 3", "open", "open"))
        self.assertEqual(r.open_queries[0].ban, frozenset({3}))
        self.assertIn(3, r.open_queries[1].present)
        self.invalid(b, "support 3", "open")

    def test_supply_rebuilds_target_and_gap(self):
        self.assertTrue(Verify.verify(seed("exact 5 1", digits=2), cert("supply 3 2 5")))
        self.invalid(seed("exact 5 2", digits=2), "supply 3 2 5")
        self.invalid(seed("exact 5 1", digits=4), "supply 3 2 5")
        self.invalid(seed("exact 5 1", digits=2), "supply 3 2 3")

    def test_joint_only_and_tail_controls(self):
        s = seed("exact 3 2", "exact 5 1", digits=4)
        node = "joint 3 19 71 3 838860 10000000000 838860"
        self.assertTrue(Verify.verify(s, cert(node)))
        for bad in ("road 3 19", "supply 3 19 3", "knapsack 3 19 71",
                    "joint 3 19 3 3 838860 10000000000 838860",
                    "joint 3 19 71 3 838860 10000000000 838861",
                    "joint 3 19 71 3 838860 -10000000000 838860",
                    "joint 11 19 71 3 838860 10000000000 838860"):
            self.invalid(s, bad)
        r = Verify.verify_summary(s, cert("joint 11 19 71 3 838860 10000000000 838860", "open"))
        self.assertEqual(r.open_queries[0].present, frozenset({7}))
        self.invalid(seed("exact 3 2", "exact 5 1", digits=5), node)

    def test_cyclotomic_target_pricing(self):
        s = Frontier.open_queries()["7x12.new7.42-2-8.h156"].seed()
        fixed = s + "exact 757 1\n"
        self.assertTrue(Verify.verify(fixed, cert("cyclo-supply 30103 39 20")))
        self.invalid(s, "cyclo-supply 30103 39 20")
        self.invalid(fixed, "cyclo-supply 30103 1 1")
        self.invalid(fixed, "cyclo-supply 30103 64 1")
        self.invalid(fixed, "cyclo-supply 30109 39 20")
        self.invalid(s, "joint-cyclo 16148168401 30103 17 10")
        self.invalid(s, "joint-cyclo 30103 16148168401 1 1")
        self.invalid(s, "joint-cyclo 30103 16148168401 17 18")
        q = Frontier.open_queries()
        for key, atom in (("11x4.f310", "cyclo-return 3221 2 1"),
                          ("13x4.f238", "cyclo-return 30941 2 1"),
                          ("11x4.f252", "cyclo-rebate 3221 4 1"),
                          ("11x4.f241", "cyclo-rebate 3221 4 1")):
            self.assertTrue(Verify.verify(q[key].seed(), cert(atom)))
        self.invalid(q["11x4.f252"].seed(), "cyclo-rebate 3221 5 1")
        self.invalid(q["11x4.f252"].seed(), "cyclo-rebate 3221 2 1")
        self.invalid(q["13x4.f238"].seed(), "cyclo-return 3221 2 1")

    def test_lte_supply_with_large_fixed_pivot(self):
        reg, _ = BigPrime._historical_q46(HERE.parents[1] / "Research/Night2400/C11/DeepLeaves.json.gz")
        q = Frontier.open_queries()
        good = q["19x46.q10.f2.h306"].seed(registry=reg)
        low = q["19x46.q10.f2.h302"].seed(registry=reg)
        self.assertTrue(Verify.verify(good, cert("lte-supply 23 8 1"), registry=reg))
        with self.assertRaises(ValueError):
            Verify.verify(low, cert("lte-supply 23 8 1"), registry=reg)
        with self.assertRaises(ValueError):
            Verify.verify(good, cert("lte-supply 23 8 1"))
        atom = "joint-lte 23 4098026841288271 8 2"
        joint_scope = q["19x46.q10.f12.h270"].seed(registry=reg)
        self.assertTrue(Verify.verify(joint_scope, cert(atom), registry=reg))
        for bad in ("joint-lte 23 4098026841288271 1 1", "joint-lte 23 4098026841288273 8 2",
                    "joint-lte 4098026841288271 23 2 8"):
            with self.assertRaises(ValueError):
                Verify.verify(joint_scope, cert(bad), registry=reg)
        index_seed = FactorIndex.parse_seed(good, registry=reg)
        self.assertIn(BigPrime.Q46, dict(index_seed.exact))
        with self.assertRaises(ValueError):
            FactorIndex.parse_seed(good)

    def test_historical_fiber_scope(self):
        fiber = seed("exact 11 4", "exact 3221 105", "ban 7", "ban 19", digits=2400)
        self.assertEqual(History._scope(fiber, "11x4-fast"), (11, 3221, 105, [7, 19]))
        for bad in (fiber.replace("ban 7\n", ""), fiber.replace("2400", "2399"),
                    fiber.replace("105", "10000"), fiber.replace("3221", "30941")):
            with self.assertRaises(ValueError):
                History._scope(bad, "11x4-fast")
        with self.assertRaises(ValueError):
            History._scope(fiber, "arbitrary-untrusted.json")

    def test_segmented_block_completion(self):
        a, b = 732541, 3500201
        self.assertEqual(Verify._rough_completion(a, a-2, False), a-1)
        self.assertEqual(Verify._rough_completion(a, a, False), a)
        self.assertEqual(Verify._rough_completion(a*a*b, b, False), b)
        self.assertEqual(Verify._rough_completion(a*b, b, False), a)
        self.assertEqual(Verify._rough_completion(3**2 * 1000003, 1000003, True), 1000003)
        self.assertEqual(Verify._rough_completion(3 * b, b, True), 3)
        self.invalid(seed("exact 3 2"), "rough-blocks 200000")
        self.invalid(seed("exact 3 2"), "rough-blocks 100000001")
        s = seed("exact 5 18", digits=26)
        self.assertTrue(Verify.verify(s, cert("rough-blocks 200001")))
        self.invalid(s, "blocks 2")
        if ENGINE:
            with tempfile.TemporaryDirectory() as directory:
                source = Path(directory) / "Seed.txt"
                result = Path(directory) / "Tree.txt"
                source.write_text(s, encoding="ascii")
                cmd = [str(ENGINE), str(source), str(result), "--nodes", "1", "--trial", "2",
                       "--rough-blocks", "200001"]
                run = subprocess.run(cmd, capture_output=True, text=True, check=True)
                self.assertEqual(result.read_text(encoding="ascii"), cert("rough-blocks 200001"), run.stdout)

    def test_signed_joint_real_and_finite_euler(self):
        q = Frontier.open_queries()["3x12.A"].seed()
        node = "joint-exact 228 20000 10000 3 500 -330000000 40"
        self.assertEqual(Verify.verify_summary(q, cert(node, *("open" for _ in range(42)))).open_leaves, 42)
        self.invalid(q, "joint 228 20000 10000 3 500 -330000000 40", *("open" for _ in range(42)))
        self.invalid(q, node, *("open" for _ in range(41)))
        self.invalid(q, "joint-exact 228 20000 10000 3 500 -0 40", *("open" for _ in range(42)))
        s = seed("exact 3 2", "present 5", "present 7", "present 13")
        self.assertTrue(Verify.verify(s, cert("euler 12 60")))
        self.assertTrue(Verify.verify(s, cert("euler 13 60")))
        self.invalid(s, "euler 12 5")
        self.invalid(seed("exact 3 2", "present 5", "present 13"), "euler 13 60")
        self.invalid(seed("exact 5 1", digits=6), "euler 13 60")

    def test_offline_ecpp_and_tamper(self):
        history = Frontier.REPO / "Research/Night2400/C11/DeepLeaves.json.gz"
        archive = json.loads(gzip.decompress(history.read_bytes()))
        q = BigPrime.Q46
        chain = archive["ecpp"][str(q)]
        registry = BigPrime.PrimeRegistry({str(q): chain})
        s = seed(f"present {q}", digits=2400)
        with self.assertRaises(ValueError):
            Verify.verify(s, cert("open"))
        self.assertFalse(Verify.verify(s, cert("open"), registry=registry))
        chain[0][4][1] = "0"
        with self.assertRaises(ValueError):
            BigPrime.PrimeRegistry({str(q): chain})

    def test_real_import_and_factor_hints(self):
        imported = Frontier.open_queries()
        self.assertNotIn("11x16", imported)
        self.assertNotIn("11x18", imported)
        self.assertNotIn("11x6", imported)
        self.assertNotIn("19x30", imported)
        self.assertEqual(imported["11x4.f228"].rows, ((11, 4), (3221, 228)))
        self.assertIn("7x12.new7.42-2-38.h58", imported)
        self.assertFalse(imported["19x46.q10.f2.h10"].supported)
        pairs = {name: q for name, q in imported.items() if q.scope == "euler-pair"}
        self.assertEqual(len(pairs), 19)
        highest = pairs["3x6.B2-102.q193.a265"]
        self.assertEqual(highest.rows, ((3, 6), (1093, 2), (398581, 102), (193, 265)))
        self.assertEqual(highest.bans, (7, 11, 13, 19, 31))
        self.assertEqual(FactorIndex.cache_text({13, 39, 341550071728321, 3221}), "13\n3221\n")
        s = FactorIndex.parse_seed(seed("exact 31 4", digits=10))
        index = FactorIndex.build_index([FactorIndex.SeedCase(s, "A", "left"),
                                         FactorIndex.SeedCase(s, "B", "right")], trial_limit=3)
        ranked = FactorIndex.ranked_residuals(index)
        self.assertTrue(ranked)
        self.assertEqual((ranked[0]["states"], ranked[0]["scopes"], ranked[0]["keys"]), (1, 2, ["A", "B"]))

    def test_engine_differential(self):
        if ENGINE is None:
            self.skipTest("--engine not supplied")
        # Use known leaves plus real exact queries, over two distinct cutoff budgets.
        cases = [seed(), seed("exact 3 8", digits=8), seed("exact 3 2"), seed("exact 3 2", "ban 7"), seed("exact 5 1", digits=2),
                 seed("exact 7 2", "ban 3"), seed("present 5", digits=4)]
        q = Frontier.open_queries()
        cases += [q[x].seed() for x in ("7x12.new7.42-2-38.h1", "3x12.A", "31x268.f102")]
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            p = Path(tmp)
            inp, out = p / "seed.txt", p / "tree.txt"
            for s in cases:
                inp.write_text(s, encoding="ascii")
                for budget in (1, 40, 250):
                    run = subprocess.run([ENGINE, str(inp), str(out), "--nodes", str(budget),
                                          "--depth", "5", "--price", "--knapsack", "1500",
                                          "--forest", "8", "--supply", "--blocks", "--propagate", "--adaptive",
                                          "--euler", "2000"],
                                         capture_output=True, text=True, timeout=10)
                    self.assertIn(run.returncode, (0, 3), run.stderr)
                    report = Verify.verify_summary(s, out.read_text(encoding="ascii"))
                    self.assertEqual(report.proved, run.returncode == 0)
                    self.assertLessEqual(sum(report.operators.values()), budget)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--engine", type=Path)
    opts, unittest_args = args.parse_known_args()
    if opts.engine:
        ENGINE = str(opts.engine.resolve())
    unittest.main(argv=[sys.argv[0], *unittest_args])
