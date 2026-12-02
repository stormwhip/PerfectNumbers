"""Reproduce delivered certificates with the compiled CPU search; cold-check each."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from BigPrime import _historical_q46, load_registry
from Frontier import REPO, open_queries
from Verify import verify_summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine", type=Path, required=True)
    p.add_argument("--prefix", default="")
    p.add_argument("--limit", type=int, default=1000)
    p.add_argument("--auto", action="store_true", help="discover weights instead of passing stored weights")
    p.add_argument("--require-proved", action="store_true", help="also require closure in automatic mode")
    a = p.parse_args()
    if a.limit < 1:
        p.error("--limit must be positive")
    ledger = json.loads((HERE / "Results.json").read_bytes())
    queries = open_queries()
    keys = ("proved_cells", "proved_q46_cells", "proved_first_fibers", "proved_high_euler_pairs")
    rows = [v for k in keys for v in ledger.get(k, [])
            if v["nodes"] == 1 and v["query"].startswith(a.prefix)][:a.limit]
    if not rows:
        p.error("no matching one-node certificates")
    engine = a.engine.resolve(strict=True)
    temp = HERE.parents[1] / ".v22-local"
    temp.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="v22-engine-", dir=temp) as folder:
        seedpath, out = Path(folder) / "Seed.txt", Path(folder) / "Proof.txt"
        primes = Path(folder) / "Primes.txt"
        q46_registry = e36_registry = None
        if any(v["query"].startswith("19x46.q10.") for v in rows):
            q46_registry, _ = _historical_q46(REPO / "Research/Night2400/C11/DeepLeaves.json.gz")
        if any(queries[v["query"]].scope == "euler-pair" for v in rows):
            e36_registry = load_registry(HERE / "Certificates/E36Primes.json")
        for row in rows:
            name = row["query"]
            registry = (q46_registry if name.startswith("19x46.q10.") else
                        e36_registry if queries[name].scope == "euler-pair" else None)
            seed = queries[name].seed(registry=registry)
            _, op = (HERE / "Certificates" / row["proof"]).read_text(encoding="ascii").splitlines()
            verb, *args = op.split()
            if verb in ("lattice-212", "lattice-210", "fiber-214", "fiber-212", "fiber-210", "fiber-172"):
                if not verify_summary(seed, "V22CERT1\n" + op + "\n", registry=registry, collect_open=False).proved:
                    raise SystemExit(f"{name}: archived exact replay failed")
                print(f"{name} PROVED by independent archived replay ({verb}); no C++ discovery", flush=True)
                continue
            if verb == "price":
                hints = Path(folder) / "Hints.txt"
                hints.write_text("".join(f"{q}\n" for q in args[1:]), encoding="ascii", newline="\n")
                flags = ["--price", "--trial", args[0], "--hints", str(hints)]
            else:
                if a.auto and verb == "lte-reserve-split":
                    hints = Path(folder) / "Hints.txt"
                    hints.write_text("".join(f"{q}\n" for q in args[5:]), encoding="ascii", newline="\n")
                    flags = ["--lte-reserve-split", args[3], "--hints", str(hints)]
                else:
                    flags = ["--" + verb] if a.auto else ["--" + verb + "-witness", *args]
            if registry:
                primes.write_text("".join(f"{q}\n" for q in sorted(registry.subjects)), encoding="ascii", newline="\n")
                flags += ["--prime-candidates", str(primes)]
            seedpath.write_text(seed, encoding="ascii", newline="\n")
            t = perf_counter()
            run = subprocess.run([str(engine), str(seedpath), str(out), "--nodes", "1",
                                  "--seconds", "30", *flags], capture_output=True, check=False,
                                 text=True, timeout=45)
            if run.returncode not in (0, 3):
                raise SystemExit(f"{name}: {run.returncode} {run.stderr}")
            s = verify_summary(seed, out.read_text(encoding="ascii"), registry=registry, collect_open=False)
            if s.proved != (run.returncode == 0) or ((not a.auto or a.require_proved) and not s.proved):
                raise SystemExit(f"{name}: unexpected engine result")
            print(f"{name} {'PROVED' if s.proved else 'OPEN'} {perf_counter()-t:.4f}s", flush=True)


if __name__ == "__main__":
    main()
