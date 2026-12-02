"""Bounded search, independent cold replay, and append-only exact-tree resume.

Run on Linux/WSL. Each engine invocation uses one worker; --workers bounds
concurrent independent seeds/leaf tasks, never more than twelve.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import heapq
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter, process_time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from BigPrime import load_registry
from Frontier import BASE, open_queries
from Verify import (HEAVY_LEAF_LIMITS, MAX_BYTES, MAX_DEPTH, MAX_OPEN_STATE_MEMBERS, MAX_SEED_EXACT, MAX_SEED_ROWS,
                    _arithmetic, _seed, verify_summary)


def atomic(path, text):
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", encoding="ascii", newline="\n", dir=path.parent,
                                     prefix=path.name + ".", suffix=".tmp", delete=False) as stream:
        stream.write(text)
        tmp = Path(stream.name)
    os.replace(tmp, path)


def seed_text(digits, state):
    return "\n".join(["V22SEED1", f"bound {digits}",
                      *(f"exact {p} {e}" for p, e in state.exact),
                      *(f"present {p}" for p in sorted(state.present)),
                      *(f"ban {p}" for p in sorted(state.ban))]) + "\n"


def metrics(summary):
    return {"status": "PROVED" if summary.proved else "OPEN", "closed_leaves": summary.closed_leaves,
            "open_leaves": summary.open_leaves, "open_members": summary.open_members, "operators": summary.operators}


def config_flags(args):
    result = ["--nodes", str(args.nodes), "--seconds", str(args.seconds), "--trial", str(args.trial),
              "--road", str(args.road)]
    if args.mode == "baseline":
        result.append("--baseline")
    if args.mode in ("price", "all"):
        result.append("--price")
    if args.mode in ("knapsack", "all"):
        result += ["--knapsack", str(args.knapsack)]
    if args.mode in ("supply", "all"):
        result.append("--supply")
    if args.mode in ("forest", "all"):
        result += ["--forest", str(args.forest)]
    if args.reduced_three:
        result.append("--reduced-three-witness")
    if args.road_reduced_three is not None:
        result += ["--road-reduced-three", str(args.road_reduced_three)]
    if args.adaptive:
        result.append("--adaptive")
    if args.propagate:
        result.append("--propagate")
    if args.blocks:
        result.append("--blocks")
    if args.cyclo_supply:
        result += ["--cyclo-supply"]
    if args.joint_cyclo:
        result += ["--joint-cyclo"]
    if args.joint_cyclo_witness:
        result += ["--joint-cyclo-witness", *(str(v) for v in args.joint_cyclo_witness)]
    if args.cyclo_return:
        result += ["--cyclo-return"]
    if args.cyclo_return_witness:
        result += ["--cyclo-return-witness", *(str(v) for v in args.cyclo_return_witness)]
    if args.cyclo_rebate:
        result += ["--cyclo-rebate"]
    if args.cyclo_rebate_witness:
        result += ["--cyclo-rebate-witness", *(str(v) for v in args.cyclo_rebate_witness)]
    if args.cyclo_quota:
        result += ["--cyclo-quota"]
    if args.cyclo_quota_witness:
        result += ["--cyclo-quota-witness", *(str(v) for v in args.cyclo_quota_witness)]
    if args.lte_supply:
        result += ["--lte-supply"]
    if args.lte_supply_witness:
        result += ["--lte-supply-witness", *(str(v) for v in args.lte_supply_witness)]
    if args.lte_reserve:
        result += ["--lte-reserve"]
    if args.lte_reserve_witness:
        result += ["--lte-reserve-witness", *(str(v) for v in args.lte_reserve_witness)]
    if args.lte_reserve_full:
        result += ["--lte-reserve-full"]
    if args.lte_reserve_full_witness:
        result += ["--lte-reserve-full-witness", *(str(v) for v in args.lte_reserve_full_witness)]
    if args.lte_reserve_affine:
        result += ["--lte-reserve-affine"]
    if args.lte_reserve_affine_witness:
        result += ["--lte-reserve-affine-witness", *(str(v) for v in args.lte_reserve_affine_witness)]
    if args.lte_reserve_return:
        result += ["--lte-reserve-return"]
    if args.lte_reserve_return_witness:
        result += ["--lte-reserve-return-witness", *(str(v) for v in args.lte_reserve_return_witness)]
    if args.lte_reserve_parity:
        result += ["--lte-reserve-parity"]
    if args.lte_reserve_parity_witness:
        result += ["--lte-reserve-parity-witness", *(str(v) for v in args.lte_reserve_parity_witness)]
    if args.lte_reserve_split is not None:
        result += ["--lte-reserve-split", str(args.lte_reserve_split)]
    if args.lte_reserve_split_witness:
        result += ["--lte-reserve-split-witness", *(str(v) for v in args.lte_reserve_split_witness)]
    if args.joint_lte:
        result += ["--joint-lte"]
    if args.joint_lte_witness:
        result += ["--joint-lte-witness", *(str(v) for v in args.joint_lte_witness)]
    if args.rough_blocks is not None:
        result += ["--rough-blocks", str(args.rough_blocks)]
    if args.euler is not None:
        result += ["--euler", str(args.euler)]
    if args.joint is not None:
        result += ["--joint", str(args.joint)]
    if args.joint_witness is not None:
        result += ["--joint-witness", *(str(v) for v in args.joint_witness)]
    if args.joint_exact_witness is not None:
        result += ["--joint-exact-witness", *(str(v) for v in args.joint_exact_witness)]
    if args.hints:
        result += ["--hints", str(args.hints.resolve())]
    if args.registry:
        result += ["--prime-candidates", str((args.output / "prime-candidates.txt").resolve())]
    return result


def parse_stats(stdout, prefix):
    all_lines = [line for line in stdout.splitlines() if line.startswith(prefix + " ")]
    if len(all_lines) != 1:
        raise ValueError(f"engine did not emit exactly one {prefix} line: {stdout[-1000:]}")
    result = {}
    for field in all_lines[0].split()[1:]:
        k, v = field.split("=", 1)
        result[k] = int(v) if v.isdecimal() else v
    return result


def measured(command, timing_file, timeout, *, limit_cpu):
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    # GNU time accounts only this child, unlike RUSAGE_CHILDREN with parallel jobs.
    full = ["/usr/bin/time", "-f", "%U %S %M %e", "-o", str(timing_file), *command]
    if limit_cpu:
        full = ["timeout", "--signal=TERM", "--kill-after=3", str(timeout), *full]
    started = perf_counter()
    try:
        run = subprocess.run(full, env=env, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=timeout + 8 if timeout else None)
    except subprocess.TimeoutExpired:
        return {"rc": 124, "wall_s": perf_counter() - started, "stdout": "", "stderr": "driver timeout"}
    value = {"rc": run.returncode, "wall_s": perf_counter() - started,
             "stdout": run.stdout, "stderr": run.stderr}
    if timing_file.exists():
        tokens = timing_file.read_text(encoding="utf-8", errors="replace").splitlines()[-1:]
        if tokens and len(tokens[0].split()) == 4:
            try:
                user, system, rss, wall = map(float, tokens[0].split())
                value.update(cpu_s=user + system, peak_kib=int(rss), measured_wall_s=wall)
            except ValueError:
                pass
    return value


def search_configuration(args, flags, depth):
    return {"engine_sha256": args.engine_sha256, "options": [*flags, "--depth", str(depth)],
            "hints_sha256": args.hints_sha256, "registry_sha256": args.registry_sha256}


def run_case(name, seed, args, registry, flags, *, depth=None, folder=None):
    folder = folder or args.output / name
    folder.mkdir(parents=True, exist_ok=True)
    seed_path = folder / "Seed.txt"
    cert_path = folder / "Tree.txt"
    candidate = folder / "Candidate.txt"
    if seed_path.exists() and seed_path.read_text(encoding="ascii") != seed:
        raise ValueError(f"seed mismatch in existing output folder: {folder}")
    atomic(seed_path, seed)
    relative_depth = args.depth if depth is None else depth
    signature = search_configuration(args, flags, relative_depth)
    receipt_path = folder / "Receipt.json"
    if cert_path.exists():
        receipt = json.loads(receipt_path.read_text(encoding="ascii")) if receipt_path.exists() else {}
        if receipt and receipt.get("configuration") != signature:
            raise ValueError(f"existing tree has a different search configuration: {folder}; use a fresh output folder or --resume-leaves")
        cert = cert_path.read_text(encoding="ascii")
        digest = sha256(cert.encode("ascii")).hexdigest()
        child_cap = relative_depth if depth is not None else MAX_DEPTH
        summary = verify_summary(seed, cert, registry=registry, collect_open=False, depth_limit=child_cap)
        # A successful resume or a crash between tree and receipt writes can
        # leave a valid newer tree. Preserve it, but do not attach stale costs.
        costs_bound = receipt.get("tree_sha256") == digest
        return {**(receipt if costs_bound else {}), "id": name, "reused": True,
                "receipt_matches_tree": costs_bound, "tree_sha256": digest,
                "certificate_bytes": len(cert), **metrics(summary)}
    run = measured([str(args.engine), str(seed_path), str(candidate), *flags, "--depth",
                    str(args.depth if depth is None else depth)], folder / "Timing.txt",
                   args.seconds + 15 if args.seconds else 0, limit_cpu=bool(args.seconds))
    if run["rc"] not in (0, 3):
        if run["rc"] == 124:
            # An interrupted preorder stream is not a replayable certificate.
            cert = "V22CERT1\nopen\n"
            run["forced_open_after_timeout"] = True
        else:
            raise ValueError(f"{name}: engine exit {run['rc']}: {run['stderr'][-1000:]}")
    else:
        cert = candidate.read_text(encoding="ascii")
        run["search"] = parse_stats(run["stdout"], "V22_RESULT")
    start = perf_counter()
    cpu = process_time()
    summary = verify_summary(seed, cert, registry=registry, collect_open=False, depth_limit=relative_depth)
    # process_time includes other verification threads when workers>1; report
    # verifier wall instead of attributing unrelated CPU time in that case.
    run["verify_wall_s"] = perf_counter() - start
    if args.workers == 1:
        run["verify_cpu_s"] = process_time() - cpu
    run.update(id=name, configuration=signature, certificate_bytes=len(cert.encode("ascii")),
               tree_sha256=sha256(cert.encode("ascii")).hexdigest(), **metrics(summary))
    if not run.get("forced_open_after_timeout") and (run["rc"] == 0) != summary.proved:
        raise ValueError(f"{name}: C++/checker status mismatch")
    atomic(cert_path, cert)
    atomic(receipt_path, json.dumps(run, indent=2, sort_keys=True) + "\n")
    return run


def reserve_heavy_leaves(used, extra):
    """Atomically reserve whole-tree budget for a candidate patch."""
    exceeds = [op for op, cap in HEAVY_LEAF_LIMITS.items() if used.get(op, 0) + extra.get(op, 0) > cap]
    if not exceeds:
        for op in HEAVY_LEAF_LIMITS:
            used[op] = used.get(op, 0) + extra.get(op, 0)
    return exceeds


def without_lte_supply(flags):
    """Disable only standalone LTE supply; joint LTE remains available."""
    out = []
    i = 0
    while i < len(flags):
        flag = flags[i]
        if flag == "--lte-supply-witness":
            i += 4
        elif flag == "--lte-supply":
            i += 1
        else:
            out.append(flag)
            i += 1
    return out


def splice_open_rows(old, rows, patches):
    if not patches:
        return old
    chunks = []
    offset = 0
    for line, repl in sorted(patches.items()):
        if not offset <= line < len(rows) or rows[line].split() != ["open"]:
            raise ValueError("verifier identified an inconsistent leaf offset")
        chunks.extend(rows[offset:line])
        chunks.extend(repl)
        offset = line+1
    chunks.extend(rows[offset:])
    return "\n".join(chunks) + "\n"


class OpenQueue:
    """Keep only the selected checked states, not every large inherited ban set."""
    def __init__(self, limit, order, bound):
        self.limit, self.order, self.bound = limit, order, bound
        self.heap = []
        self.wall = 0.0

    def __call__(self, line, depth, state):
        if self.limit == 0:
            return
        if self.order == "dfs":
            if len(self.heap) < self.limit:
                self.heap.append((line, depth, state))
            return
        t = perf_counter()
        raw = _arithmetic(state)
        entry = (-(self.bound//(raw.x*raw.d)), -line, depth, state)
        if len(self.heap) < self.limit:
            heapq.heappush(self.heap, entry)
        elif entry > self.heap[0]:
            heapq.heapreplace(self.heap, entry)
        self.wall += perf_counter()-t

    def chosen(self):
        if self.order == "dfs":
            return self.heap
        return [(-line, depth, state) for _,line,depth,state in sorted(self.heap, reverse=True)]


def resume_case(name, seed, args, registry, flags):
    folder = args.output / name
    path = folder / "Tree.txt"
    if not path.exists():
        raise ValueError(f"{name}: no existing verified tree to resume")
    if (folder / "Seed.txt").read_text(encoding="ascii") != seed:
        raise ValueError(f"{name}: existing seed differs from current scope")
    initial_start = perf_counter()
    old = path.read_text(encoding="ascii")
    bound, _ = _seed(seed, registry)
    digits = len(str(bound))-1
    selection = OpenQueue(args.resume_leaves, args.resume_order, bound)
    summary = verify_summary(seed, old, registry=registry, collect_open=False, open_selector=selection)
    initial_verify_wall = perf_counter() - initial_start - selection.wall
    old_digest = sha256(old.encode("ascii")).hexdigest()
    patches = {}
    runs = []
    heavy_counts = {op: summary.operators.get(op, 0) for op in HEAVY_LEAF_LIMITS}
    skipped = []
    cached_leaves = {}
    cache_bytes = 0
    old_lines = old.splitlines()
    tree_bytes = sum(len(row) + 1 for row in old_lines)
    tree_members = summary.open_members
    ranking_started = perf_counter()
    selected = selection.chosen()
    resume_start = perf_counter()
    ranking_wall = selection.wall + resume_start-ranking_started
    for line, depth, state in selected:
        if args.resume_seconds and perf_counter() - resume_start >= args.resume_seconds:
            break
        child_depth = min(args.depth, MAX_DEPTH - depth)
        if len(state.exact) > MAX_SEED_EXACT or 1+len(state.exact)+len(state.present)+len(state.ban) > MAX_SEED_ROWS:
            skipped.append({"line": line, "resource_limits": ["standalone-seed-rows"]})
            continue
        effective_flags = flags
        if args.resume_lte_fallback and heavy_counts["lte-supply"] >= HEAVY_LEAF_LIMITS["lte-supply"]:
            effective_flags = without_lte_supply(flags)
        configuration = json.dumps(search_configuration(args, effective_flags, child_depth), sort_keys=True)
        variant = sha256(configuration.encode("ascii")).hexdigest()[:16]
        sub = folder / "Resume" / old_digest[:16] / str(line) / variant
        text = seed_text(digits, state)
        if len(text) > MAX_BYTES:
            skipped.append({"line": line, "resource_limits": ["standalone-seed-bytes"]})
            continue
        key = (text, configuration)
        if key not in cached_leaves:
            receipt = run_case(f"{name}:{line}", text, args, registry, effective_flags, depth=child_depth, folder=sub)
            repl = (sub / "Tree.txt").read_text(encoding="ascii").splitlines()[1:]
            debit = len(text) + len(configuration) + 128*len(repl) + sum(map(len, repl))
            if cache_bytes + debit <= 4_000_000:
                cached_leaves[key] = (line, receipt, repl)
                cache_bytes += debit
            runs.append(receipt)
        else:
            source, original, repl = cached_leaves[key]
            receipt = {"id": f"{name}:{line}", "same_verified_state_as": source,
                       "status": original["status"], "operators": original["operators"],
                       "open_members": original["open_members"]}
            runs.append(receipt)
        if len(repl) == 1 and repl[0].split() == ["open"]:
            continue
        projected = tree_bytes + sum(len(row)+1 for row in repl) - (len(old_lines[line])+1)
        if projected > MAX_BYTES:
            skipped.append({"line": line, "resource_limits": ["certificate-bytes"]})
            continue
        projected_members = tree_members + receipt["open_members"] - (1+len(state.exact)+len(state.present)+len(state.ban))
        # Large OPEN trees can still resume with streamed states, but patches
        # must not grow an already over-limit member count.
        if projected_members > max(MAX_OPEN_STATE_MEMBERS, tree_members):
            skipped.append({"line": line, "resource_limits": ["open-state-members"]})
            continue
        exceeds = reserve_heavy_leaves(heavy_counts, receipt["operators"])
        if exceeds:
            skipped.append({"line": line, "resource_limits": exceeds})
            continue
        patches[line] = repl
        tree_bytes = projected
        tree_members = projected_members
    searched_wall = perf_counter() - resume_start
    assembly_start = perf_counter()
    new = splice_open_rows(old, old_lines, patches)
    assembly_wall = perf_counter() - assembly_start
    final_start = perf_counter()
    verified = verify_summary(seed, new, registry=registry, collect_open=False) if patches else summary
    final_wall = perf_counter() - final_start
    if patches:
        if verified.open_members != tree_members or len(new) != tree_bytes:
            raise ValueError("resume resource accounting differs from independent replay")
        atomic(folder / f"Tree-{old_digest[:16]}.txt", old)
        atomic(path, new)
    result = {"id": name, "previous": metrics(summary), "previous_tree_sha256": old_digest,
              "tree_sha256": sha256(new.encode("ascii")).hexdigest(),
              "resumed": len(patches), "resume_order": args.resume_order,
              "resume_seconds_soft_cap": args.resume_seconds, "resume_wall_s": perf_counter() - resume_start,
              "phase_wall_s": {"initial_replay": initial_verify_wall, "ranking": ranking_wall, "search": searched_wall,
                               "assembly": assembly_wall, "final_replay": final_wall},
              "runs": runs, "skipped_patches": skipped, "certificate_bytes": len(new.encode("ascii")), **metrics(verified)}
    atomic(folder / "ResumeReceipt.json", json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--mode", choices=["baseline", "basic", "price", "knapsack", "forest", "supply", "all"], default="basic")
    parser.add_argument("--nodes", type=int, default=20000)
    parser.add_argument("--seconds", type=int, default=5)
    parser.add_argument("--depth", type=int, default=20)
    parser.add_argument("--trial", type=int, default=1000)
    parser.add_argument("--road", type=int, default=10000)
    parser.add_argument("--reduced-three", action="store_true", help="narrow reduced-gain terminal on the fixed (3,12):B signature")
    parser.add_argument("--road-reduced-three", type=int, metavar="B", help="narrow ordered support branch on the (3,12):B signature")
    parser.add_argument("--knapsack", type=int, default=10000)
    parser.add_argument("--forest", type=int, default=8)
    parser.add_argument("--adaptive", action="store_true")
    parser.add_argument("--propagate", action="store_true")
    parser.add_argument("--blocks", action="store_true")
    parser.add_argument("--cyclo-supply", action="store_true", help="single-target cyclotomic pricing when Euler is fixed")
    parser.add_argument("--joint-cyclo", action="store_true", help="bounded two-target cyclotomic pricing including vacant Euler")
    parser.add_argument("--joint-cyclo-witness", type=int, nargs=4, metavar=("P", "Q", "NUM", "DEN"))
    parser.add_argument("--cyclo-return", action="store_true", help="single-target pricing including bounded Euler return")
    parser.add_argument("--cyclo-return-witness", type=int, nargs=3, metavar=("P", "NUM", "DEN"))
    parser.add_argument("--cyclo-rebate", action="store_true", help="finite distinct-base correction to cyclotomic pricing")
    parser.add_argument("--cyclo-rebate-witness", type=int, nargs=3, metavar=("P", "NUM", "DEN"))
    parser.add_argument("--cyclo-quota", action="store_true", help="joint valuation quota for finite distinct-base rebates")
    parser.add_argument("--cyclo-quota-witness", type=int, nargs=3, metavar=("P", "NUM", "DEN"))
    parser.add_argument("--lte-supply", action="store_true", help="include ramified index valuations and exact linear Euler intervals")
    parser.add_argument("--lte-supply-witness", type=int, nargs=3, metavar=("P", "NUM", "DEN"))
    parser.add_argument("--lte-reserve", action="store_true", help="price ordinary top-up after reserving anonymous mandatory mass")
    parser.add_argument("--lte-reserve-witness", type=int, nargs=3, metavar=("P", "W", "F"))
    parser.add_argument("--lte-reserve-full", action="store_true", help="price both nonlinear and linear Euler top-ups")
    parser.add_argument("--lte-reserve-full-witness", type=int, nargs=3, metavar=("P", "W", "F"))
    parser.add_argument("--lte-reserve-affine", action="store_true", help="include exact affine sieve for long linear-return windows")
    parser.add_argument("--lte-reserve-affine-witness", type=int, nargs=3, metavar=("P", "W", "F"))
    parser.add_argument("--lte-reserve-return", action="store_true", help="include the exact exterior Euler returned cofactor")
    parser.add_argument("--lte-reserve-return-witness", type=int, nargs=3, metavar=("P", "W", "F"))
    parser.add_argument("--lte-reserve-parity", action="store_true", help="also bound exterior Euler by square completion")
    parser.add_argument("--lte-reserve-parity-witness", type=int, nargs=3, metavar=("P", "W", "F"))
    parser.add_argument("--lte-reserve-split", type=int, metavar="R", help="enable bounded exact prime-power refinement")
    parser.add_argument("--lte-reserve-split-witness", type=int, nargs="+", metavar="VALUE",
                        help="P W F R COUNT PRIME...; separate following IDs with --")
    parser.add_argument("--joint-lte", action="store_true", help="ramified two-target valuation and Euler-return price")
    parser.add_argument("--joint-lte-witness", type=int, nargs=4, metavar=("P", "Q", "WP", "WQ"))
    parser.add_argument("--rough-blocks", type=int, metavar="R", help="also try cyclotomic block completion with 200000 < R <= 100000000")
    parser.add_argument("--euler", type=int, metavar="T", help="finite Euler-return census through candidate cap T")
    parser.add_argument("--joint", type=int, metavar="T", help="bounded joint-dual witness search through prime horizon T")
    parser.add_argument("--joint-witness", type=int, nargs=5, metavar=("B", "P", "MU", "ETA", "TAU"))
    parser.add_argument("--joint-exact-witness", type=int, nargs=5, metavar=("B", "P", "MU", "ETA", "TAU"))
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--hints", type=Path)
    parser.add_argument("--registry", type=Path)
    parser.add_argument("--legacy", type=Path, help="also run diagnostic V21 with this prepared data directory")
    parser.add_argument("--resume-leaves", type=int, default=0)
    parser.add_argument("--resume-lte-fallback", action="store_true",
                        help="disable standalone LTE supply for new leaf search after its parent cap is full")
    parser.add_argument("--resume-seconds", type=int, default=0,
                        help="soft total wall budget for new leaf work per resumed query (0: unlimited)")
    parser.add_argument("--resume-order", choices=("dfs", "headroom"), default="dfs",
                        help="select open leaves by tree order or exact residual mass headroom")
    parser.add_argument("ids", nargs="+")
    args = parser.parse_args()
    if args.road_reduced_three is not None and not 4 <= args.road_reduced_three <= 20001:
        parser.error("--road-reduced-three requires 4 <= B <= 20001")
    if args.lte_reserve_split is not None and not 2 <= args.lte_reserve_split <= 100_000_000:
        parser.error("--lte-reserve-split requires 2 <= R <= 100000000")
    if args.lte_reserve_split_witness:
        fields = args.lte_reserve_split_witness
        if len(fields) < 6 or fields[4] != len(fields)-5 or not 1 <= fields[4] <= 64:
            parser.error("--lte-reserve-split-witness expects P W F R COUNT and COUNT primes (1–64)")
    if (not 1 <= args.workers <= 12 or not 0 <= args.depth <= MAX_DEPTH
            or args.resume_leaves < 0 or args.resume_seconds < 0):
        parser.error("invalid worker, depth or resume limit")
    if args.resume_seconds and not args.resume_leaves:
        parser.error("--resume-seconds needs --resume-leaves")
    if args.legacy and args.seconds <= 0:
        parser.error("a positive --seconds budget is required for V21")
    if args.rough_blocks is not None and not 200000 < args.rough_blocks <= 100_000_000:
        parser.error("--rough-blocks requires 200000 < R <= 100000000")
    if (args.joint_witness is not None or args.joint_exact_witness is not None) and args.joint is None:
        parser.error("joint witness options need --joint T")
    if args.joint_witness is not None and args.joint_exact_witness is not None:
        parser.error("choose one explicit joint witness")
    if len(set(args.ids)) != len(args.ids):
        parser.error("duplicate query ID")
    args.engine = args.engine.resolve()
    args.engine_sha256 = sha256(args.engine.read_bytes()).hexdigest()
    args.hints_sha256 = sha256(args.hints.read_bytes()).hexdigest() if args.hints else None
    args.registry_sha256 = sha256(args.registry.read_bytes()).hexdigest() if args.registry else None
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    registry = load_registry(args.registry) if args.registry else None
    if registry:
        atomic(args.output / "prime-candidates.txt", "".join(f"{p}\n" for p in sorted(registry.subjects)))
    queries = open_queries()
    if set(args.ids) - queries.keys():
        parser.error("unknown, stale or excluded research query")
    flags = config_flags(args)

    def task(name):
        seed = queries[name].seed(registry=registry)
        _seed(seed, registry=registry)
        run = (resume_case if args.resume_leaves else run_case)(name, seed, args, registry, flags)
        if args.legacy:
            folder = args.output / name
            legacy_dir = args.legacy.resolve()
            old = measured([str(legacy_dir / "LegacyProbe"), str(folder / "Seed.txt"), str(legacy_dir), "--no-prefix-lp"],
                           folder / "LegacyTiming.txt", args.seconds, limit_cpu=True)
            if old["rc"] in (0, 3):
                old["search"] = parse_stats(old["stdout"], "V21_PROBE")
            old["verified_exclusions"] = 0  # No independent proof object from V21.
            run["legacy"] = old
        run["query"] = {"key": queries[name].key, "shards": queries[name].shards, "scope": queries[name].scope,
                        "source": queries[name].source, "note": queries[name].note}
        return run

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        runs = list(pool.map(task, args.ids))
    report = {"baseline": BASE, "mode": args.mode, "budget": {"nodes": args.nodes, "seconds": args.seconds,
              "depth": args.depth, "workers": args.workers, "trial": args.trial, "road": args.road}, "runs": runs}
    atomic(args.output / "Runs.json", json.dumps(report, indent=2, sort_keys=True) + "\n")
    for run in runs:
        print(run["id"], run["status"], "closed leaves", run["closed_leaves"], "open leaves", run["open_leaves"])


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from None
