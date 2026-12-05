"""Import V22 OPEN leaves after complete replay of a valid (possibly open) tree."""
from __future__ import annotations

import hashlib
import json
from math import gcd, prod
from pathlib import Path
import subprocess
import sys

ROOT_ORDER = (19, 7, 11, 31, 13, 3, 5, 17)


def obligations(exact, present, banned, bound):
    x = prod(p**e for p, e in exact)
    sigma = prod((p**(e+1)-1)//(p-1) for p, e in exact)
    odd = sigma//(sigma & -sigma)
    d = odd//gcd(odd, x)
    returns, conflicts = [], []
    for p, e in exact:
        residual, v = sigma, 0
        while residual % p == 0:
            residual //= p
            v += 1
        if v > e or p in banned:
            conflicts.append(str(p))
        if v < e:
            returns.append([p, e-v])
    conflicts.extend(str(p) for p in banned if d % p == 0 or p in present)
    return {"fixed_rows": [list(pair) for pair in exact], "forced_primes": present,
            "banned_primes": banned, "required_returns": returns,
            "euler_fixed": next((p for p, e in exact if e % 2), None),
            "fixed_mass": str(x), "forced_odd_divisor": str(d), "bound": str(bound),
            "fixed_abundancy": [str(sigma), str(x)], "unpaid_multiplier_cap": str(bound//(x*d)),
            "elementary_conflicts": sorted(set(conflicts), key=int)}


def import_open(repo: Path, seed: Path, tree: Path, key, registry: Path | None = None):
    """Only accept a key proved to describe the entire seed scope.

    Inputs may be outside the checkout. Provenance stores content hashes (not
    host-specific absolute paths). A replay error publishes no partial records.
    """
    checker = repo / "Research" / "ProofTreeV22" / "Verify.py"
    checker_rel = checker.relative_to(repo).as_posix()
    p, e = key
    if p not in ROOT_ORDER or e < 1:
        raise ValueError("not a canonical root/exponent key")
    seed_lines = seed.read_text(encoding="ascii").splitlines()
    if f"exact {p} {e}" not in seed_lines or any(
            f"ban {q}" not in seed_lines for q in ROOT_ORDER[:ROOT_ORDER.index(p)]):
        raise ValueError("seed does not establish the canonical key")
    bound = 10**int(seed_lines[1].split()[1])
    paths = {"checker": checker, "seed": seed, "tree": tree}
    command = [sys.executable, "-I", "-S", "-B", str(checker), str(seed), str(tree), "--summary"]
    if registry is not None:
        command += ["--prime-registry", str(registry)]
        paths["prime_registry"] = registry
    provenance = {name: {"name": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                  for name, path in paths.items()}
    output = subprocess.run(command, check=True, capture_output=True, text=True)
    if any(hashlib.sha256(path.read_bytes()).hexdigest() != provenance[name]["sha256"]
           for name, path in paths.items()):
        raise ValueError("replay inputs changed while checking")
    result = json.loads(output.stdout)
    if result["status"] not in {"OPEN", "PROVED"} or len(result["open_queries"]) != result["open_leaves"]:
        raise ValueError("inconsistent checker summary")
    if (result["status"] == "OPEN") != bool(result["open_queries"]):
        raise ValueError("inconsistent checker terminal status")
    rows = []
    for query in result["open_queries"]:
        stable = [list(key), int(query["line"]), provenance["seed"]["sha256"], provenance["tree"]["sha256"]]
        identity = hashlib.sha256(json.dumps(stable, separators=(",", ":")).encode("ascii")).hexdigest()
        rows.append({"id": identity, "status": "OPEN", "key": list(key), "scope": "v22_open_leaf",
                     "source": checker_rel, "path": tree.name, "coordinates": [query["line"]],
                     "semantic_class": "search_unresolved", "evidence_status": "checker_accepts_partial_tree",
                     "arithmetic": obligations(query["exact"], query["present"], query["ban"], bound),
                     "provenance": provenance, "replay": {"node_ordinal": query["line"], "depth": query["depth"],
                                                            "operators": result["operators"]}})
    return rows
