"""Run one reproducible CGTD research round; does not modify the proof ledger."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile

from Engine.Bottlenecks import analyze
from Engine.Carrier import bind as bind_carrier
from Engine.Discovery import discover
from Engine.EulerReturn import bind as bind_euler_return
from Engine.Frontier import extract
from Engine.Impact import evaluate
from Engine.Models import measure
from Engine.V22 import import_open

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def atomic_text(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(contents)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def write_json(path, value):
    atomic_text(path, json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n")


def store(path, rows, snapshot):
    with sqlite3.connect(path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS frontier (
            snapshot TEXT NOT NULL, id TEXT NOT NULL, p INTEGER NOT NULL,
            e INTEGER NOT NULL, status TEXT NOT NULL, payload TEXT NOT NULL,
            PRIMARY KEY(snapshot, id))""")
        db.execute("CREATE INDEX IF NOT EXISTS frontier_key ON frontier(snapshot,p,e,status)")
        db.executemany("INSERT OR IGNORE INTO frontier VALUES (?,?,?,?,?,?)", [
            (snapshot, row["id"], *row["key"], row["status"], canonical(row)) for row in rows
        ])


def stage(out, label, fingerprint, compute, *, resume):
    target = out / (label + ".json")
    if resume and target.is_file():
        try:
            cached = json.loads(target.read_text(encoding="utf-8"))
            if (cached["input_digest"] == fingerprint
                    and cached["result_digest"] == digest(cached["result"])):
                return cached["result"]
        except (KeyError, TypeError, ValueError):
            pass
    result = compute()
    write_json(target, {"input_digest": fingerprint, "result_digest": digest(result), "result": result})
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=REPO, help="PerfectNumbers input checkout")
    parser.add_argument("--out", type=Path, default=HERE / "runs", help="research output directory")
    parser.add_argument("--seed", type=int, default=2400)
    parser.add_argument("--targeted-trials", type=int, default=12,
                        help="maximum small prime bases tried per targeted search profile")
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2,
                        help="bottleneck and conjecture stages can run independently")
    parser.add_argument("--fresh", action="store_true", help="ignore cached stage results")
    parser.add_argument("--holdout", action="append", nargs=2, type=int, default=None,
                        metavar=("P", "E"), help="reserve a key from conjecture generation; repeatable")
    parser.add_argument("--v22", action="append", nargs=4, default=[], metavar=("P", "E", "SEED", "TREE"),
                        help="import OPEN leaves from a cold-checked V22 tree; repeatable")
    parser.add_argument("--v22-registry", type=Path, help="optional offline registry for all --v22 inputs")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    repo = args.repo.resolve()
    holdout = {tuple(k) for k in (args.holdout if args.holdout is not None else [(3, 12), (31, 268)])}
    rows = list(extract(repo))
    imported = {r["id"]: r for p, e, seed, tree in args.v22
                for r in import_open(repo, Path(seed), Path(tree), (int(p), int(e)), args.v22_registry)}
    rows = sorted(rows + list(imported.values()), key=lambda row: (row["key"], row["id"]))
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("frontier adapter emitted duplicate IDs")
    snapshot = digest(rows)
    atomic_text(args.out / "frontier.jsonl", "".join(canonical(row) + "\n" for row in rows))
    store(args.out / "frontier.sqlite3", rows, snapshot)
    code_paths = [Path(__file__).resolve(), *(HERE / 'Engine').glob('*.py'),
                  *(HERE / 'Verifier').glob('*.py')]
    implementation = {p.relative_to(HERE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in sorted(code_paths)}
    fingerprint = digest([snapshot, implementation, args.seed, args.targeted_trials, sorted(holdout)])
    resume = not args.fresh
    train = [row for row in rows if tuple(row["key"]) not in holdout]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        bottleneck = pool.submit(stage, args.out, "bottlenecks", fingerprint,
                                 lambda: analyze(rows), resume=resume)
        conjectures = pool.submit(stage, args.out, "conjectures", fingerprint,
                                  lambda: discover(train, seed=args.seed, targeted_trials=args.targeted_trials),
                                  resume=resume)
        evidence = conjectures.result()
        bottleneck.result()
    euler = stage(args.out, "euler_return", fingerprint, lambda: bind_euler_return(rows), resume=resume)
    euler_ids = [m["id"] for m in euler["matched_open_rows"]]
    input_ids = [m["id"] for m in euler["matched_open_rows"] if m["input_only"]]
    metrics = stage(args.out, "impact", digest([fingerprint, evidence, euler]),
                    lambda: evaluate(rows, evidence, holdout=holdout, checked_exclusions={
                        "input_return_price_only": input_ids,
                        "input_and_output_return_price": euler_ids}), resume=resume)
    carrier = stage(args.out, "carrier", fingerprint, lambda: bind_carrier(rows), resume=resume)
    projection = stage(args.out, "projection_ablation", fingerprint,
                       lambda: measure(rows, holdout), resume=resume)
    manifest = {"frontier_digest": snapshot, "rows": len(rows), "seed": args.seed,
                "experiment_digest": fingerprint, "implementation": implementation,
                "proof_ledger_changed": False, "whole_keys_closed": 0, "whole_shards_closed": 0,
                "impact_digest": digest(metrics), "projection_digest": digest(projection),
                "carrier_digest": digest(carrier), "euler_return_digest": digest(euler),
                "exact_axis_heights_closed": sum(m["whole_exponent_scope"] for m in euler["matched_open_rows"])}
    write_json(args.out / "manifest.json", manifest)
    print(canonical(manifest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
