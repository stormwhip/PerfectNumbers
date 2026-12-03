"""Independently replay one cache-derived f18.h34 size terminal and optional graft."""
import argparse
import gzip
from hashlib import sha256
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "ProofTreeV22"))
from BigPrime import load_registry, prime64
from Run import atomic, splice_open_rows
from Verify import MAX_DEPTH, _arithmetic, _seed, _size, verify_summary

T = 243270318891483838103593381595151809701
ROOT_SEED = f"V22SEED1\nbound 2400\nexact 19 30\nexact {T} 18\nexact 42409 34\n"
PARENT_SHA = "fc8b20dabafe5ace86ffc0f666314e7d55bba203c092f5edf65bc2b912939609"
ROW, DEPTH = 34573, 11  # zero-based physical line, including the header
DESCENDANT = (346721, 4309650731, 4570285651)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent", type=Path, default=HERE / "Pilot34Parent.v22.gz",
                   help="C's frozen F18_34.v22, plain or gzip; defaults to the bundled tree")
    p.add_argument("--leaf-only", action="store_true", help="verify only the separate exact leaf")
    p.add_argument("--output", type=Path, help="save verified graft to a different plain text file")
    a = p.parse_args()
    if a.output and (a.leaf_only or a.output.resolve() == a.parent.resolve()):
        p.error("--output needs parent replay and must not overwrite it")
    reg = load_registry(RESEARCH / "Dec04Frontier2400/Root1930/Registry.json")
    seed = (HERE / "Pilot34.seed").read_text(encoding="ascii")
    proof = (HERE / "Pilot34.v22").read_text(encoding="ascii")
    bound, leaf = _seed(seed, reg)
    ar = _arithmetic(leaf)
    q, e = 34695907, dict(leaf.exact)[34695907]
    assert e == 4 and all(prime64(c) and ar.d % c == 0 for c in DESCENDANT)
    assert (q**5 - 1) // (q - 1) == prod((11, 101, 191, *DESCENDANT))
    labels = list(map(int, proof.splitlines()[1].split()[1:]))
    margin = _size(leaf, ar, labels)
    assert margin > bound and all(_size(leaf, ar, [c for c in labels if c != q]) <= bound for q in DESCENDANT)
    checked = verify_summary(seed, proof, registry=reg, depth_limit=MAX_DEPTH - DEPTH, collect_open=False)
    assert (checked.closed_leaves, checked.open_leaves) == (1, 0)
    print(f"Verified exact leaf: 1 closed / 0 open; floor10(size)={len(str(margin))-1}", flush=True)
    if not a.leaf_only:
        opener = gzip.open if a.parent.suffix == ".gz" else open
        with opener(a.parent, "rt", encoding="ascii") as f:
            tree = f.read()  # normalize CRLF
        if sha256(tree.encode("ascii")).hexdigest() != PARENT_SHA:
            raise ValueError("unexpected parent SHA-256")
        found = []

        def select(i, depth, state):
            if i == ROW:
                found.append((depth, state))

        before = verify_summary(ROOT_SEED, tree, registry=reg, collect_open=False, open_selector=select)
        assert found == [(DEPTH, leaf)] and (before.closed_leaves, before.open_leaves) == (13002, 174)
        graft = splice_open_rows(tree, tree.splitlines(), {ROW: proof.splitlines()[1:]})
        after = verify_summary(ROOT_SEED, graft, registry=reg, collect_open=False)
        assert (after.closed_leaves, after.open_leaves) == (13003, 173)
        print(f"Verified parent graft: 13003 closed / 173 open; sha256={sha256(graft.encode('ascii')).hexdigest()}")
        if a.output:
            atomic(a.output, graft)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run with assertions enabled")
    main()
