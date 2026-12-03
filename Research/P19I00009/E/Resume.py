"""Resume independently verified V22 trees from an explicit seed (Linux/WSL)."""
from __future__ import annotations

import argparse
import fcntl
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
from types import SimpleNamespace
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "ProofTreeV22"))
import Run
from BigPrime import load_registry
from Verify import MAX_BYTES, MAX_DEPTH, _seed, verify_summary

ROOT = RESEARCH / "Dec04Frontier2400/Root1930"
PRIME64_LIMIT = 2**64
PROFILES = {
    "basic": (),
    "adaptive": ("--adaptive", "--propagate", "--blocks", "--price", "--supply"),
    "paired": ("--adaptive", "--propagate", "--blocks", "--cyclo-supply", "--joint-cyclo",
               "--lte-supply", "--price", "--supply", "--forest", "32", "--knapsack", "3000",
               "--cyclo-quota", "--lte-reserve-affine", "--lte-reserve-return"),
}


def canonical_file(path):
    """Normalize CRLF (but not bare CR) before verifier and stable hashing."""
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as fh:
        raw = fh.read(2 * MAX_BYTES + 1)
    text = raw.decode("ascii").replace("\r\n", "\n")
    if len(text) > MAX_BYTES:
        raise ValueError(f"input exceeds the V22 byte limit: {path}")
    return text


def digest(raw):
    return sha256(raw).hexdigest()


def verify_tree(seed, tree, prime):
    return Run.metrics(verify_summary(seed, tree, registry=prime, collect_open=False))


def execute(a, folder):
    seed = canonical_file(a.seed)
    registry_paths = ([] if a.no_root_registry else [ROOT / "Registry.json"]) + a.registry
    # A candidate list is not a registry; all usable large primes must replay ECPP.
    subjects = frozenset(p for path in registry_paths for p in load_registry(path).subjects)
    if a.candidates is None:
        allowed = set(subjects)
        dropped = 0
    else:
        tokens = canonical_file(a.candidates).splitlines()
        if not all(re.fullmatch(r"[1-9][0-9]{0,2466}", t) and int(t) >= PRIME64_LIMIT for t in tokens):
            raise ValueError("candidate list must contain one canonical large prime token per line")
        desired = set(map(int, tokens))
        allowed, dropped = desired & subjects, len(desired - subjects)
    prime = subjects.__contains__
    _, state = _seed(seed, prime)
    allowed.update(p for p in (set(dict(state.exact)) | state.ban | state.present) if p >= PRIME64_LIMIT)
    seed_path, tree_path = folder / "Seed.txt", folder / "Tree.txt"
    if seed_path.exists() and canonical_file(seed_path) != seed:
        raise ValueError(f"workspace seed differs from supplied seed: {folder}")
    if tree_path.exists() and not seed_path.exists():
        raise ValueError("workspace tree lacks its original seed")
    if a.import_tree:
        if tree_path.exists():
            raise ValueError("workspace already has a tree; omit --import-tree to continue")
        tree = canonical_file(a.import_tree)
        verified = verify_tree(seed, tree, prime)
        Run.atomic(seed_path, seed)
        Run.atomic(tree_path, tree)
        receipt = {"tree_sha256": digest(tree.encode("ascii")), "seed_sha256": digest(seed.encode("ascii")),
                   "source": str(a.import_tree.resolve()), **verified}
        Run.atomic(folder / "ImportReceipt.json", json.dumps(receipt, indent=2, sort_keys=True) + "\n")
        if not a.resume_leaves:
            return receipt
    if a.verify_only:
        tree = canonical_file(tree_path)
        return {"tree_sha256": digest(tree.encode("ascii")), **verify_tree(seed, tree, prime)}
    if tree_path.exists() and not a.resume_leaves:
        tree = canonical_file(tree_path)
        return {"tree_sha256": digest(tree.encode("ascii")), **verify_tree(seed, tree, prime), "reused": True}
    engine = a.engine.resolve(strict=True)
    if a.resume_leaves and tree_path.exists():
        # Preserve large labels inherited by standalone children even when a
        # narrow discovery list excludes them. Stock resume replays the tree.
        allowed.update(int(t) for t in re.findall(r"\b[1-9][0-9]{19,2466}\b", canonical_file(tree_path))
                       if int(t) in subjects)
    if len(allowed) > 2048:
        raise ValueError("too many certified search candidates; supply a narrower --candidates file")
    allow_text = "".join(f"{p}\n" for p in sorted(allowed))
    allow_digest = digest(allow_text.encode("ascii"))
    allow_path = folder / f"Candidates-{allow_digest[:16]}.txt"
    if not allow_path.exists() or canonical_file(allow_path) != allow_text:
        Run.atomic(allow_path, allow_text)
    registry_hash = digest(json.dumps([sorted(subjects), allow_digest]).encode("ascii"))
    # Run.run_case supplies the actual child-relative depth itself.
    flags = ["--nodes", str(a.nodes), "--seconds", str(a.seconds), "--trial", str(a.trial),
             "--road", str(a.road), *PROFILES[a.profile]]
    if allow_text:
        flags += ["--prime-candidates", str(allow_path)]
    hint_digest = None
    if a.hints:
        hints_text = canonical_file(a.hints)
        hint_digest = digest(hints_text.encode("ascii"))
        hint_path = folder / f"Hints-{hint_digest[:16]}.txt"
        if not hint_path.exists() or canonical_file(hint_path) != hints_text:
            Run.atomic(hint_path, hints_text)
        flags += ["--factor-cache", str(hint_path)]
    opts = SimpleNamespace(engine=engine, engine_sha256=digest(engine.read_bytes()),
                           hints_sha256=hint_digest, registry_sha256=registry_hash, output=folder.parent,
                           workers=1, depth=a.depth, seconds=a.seconds,
                           resume_leaves=a.resume_leaves, resume_order=a.resume_order,
                           resume_seconds=a.resume_seconds, resume_lte_fallback=True)
    if a.resume_leaves:
        result = Run.resume_case(folder.name, seed, opts, prime, flags)
    else:
        result = Run.run_case(folder.name, seed, opts, prime, flags)
    return {"certified_search_candidates": len(allowed), "uncertified_candidates_omitted": dropped, **result}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=Path, required=True, help="explicit V22SEED1 input; not inferred from a filename")
    p.add_argument("--workspace", type=Path, required=True, help="private, writable checkpoint directory")
    p.add_argument("--import-tree", type=Path, help="cold-check/cache an existing V22CERT1 tree (may be .gz)")
    p.add_argument("--verify-only", action="store_true", help="replay existing checkpoint without searching")
    p.add_argument("--engine", type=Path, help="compiled V22; not needed for import or verification alone")
    p.add_argument("--registry", type=Path, action="append", default=[], help="add an offline V22ECPP1 registry; repeatable")
    p.add_argument("--no-root-registry", action="store_true", help="do not load the default Root1930 registry")
    p.add_argument("--candidates", type=Path, help="narrow large-prime discovery list; uncertified candidates are omitted")
    p.add_argument("--hints", type=Path, help="optional uint64 factor hints (verified by V22 before use)")
    p.add_argument("--profile", choices=PROFILES, default="adaptive")
    p.add_argument("--nodes", type=int, default=200)
    p.add_argument("--seconds", type=int, default=2)
    p.add_argument("--depth", type=int, default=10)
    p.add_argument("--trial", type=int, default=75000)
    p.add_argument("--road", type=int, default=10000)
    p.add_argument("--resume-leaves", type=int, default=0)
    p.add_argument("--resume-order", choices=("dfs", "headroom"), default="dfs")
    p.add_argument("--resume-seconds", type=int, default=0, help="soft batch budget; 0 means no batch cap")
    a = p.parse_args()
    if (a.nodes < 1 or not 0 <= a.depth <= MAX_DEPTH or not 1 <= a.seconds <= 86400 or a.trial < 2
            or a.road < 3 or a.resume_leaves < 0 or a.resume_seconds < 0):
        p.error("invalid search limits")
    if a.verify_only and (a.import_tree or a.resume_leaves):
        p.error("--verify-only cannot import or resume a tree")
    if a.resume_seconds and not a.resume_leaves:
        p.error("--resume-seconds needs --resume-leaves")
    folder = a.workspace.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / ".p19.lock").open("a", encoding="ascii") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            p.error("checkpoint is already in use; choose a separate workspace")
        if a.engine is None and (a.resume_leaves or not (a.import_tree or a.verify_only or (folder / "Tree.txt").exists())):
            p.error("--engine is required for search")
        result = execute(a, folder)
        print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from None
