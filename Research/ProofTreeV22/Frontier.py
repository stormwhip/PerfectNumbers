"""Translate pinned research ledger scopes to raw V22 theorem queries.

Ledger entries are scheduling metadata, never proof axioms. A proof is checked
against the generated query, which rederives its local arithmetic and bans.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Verify import _arithmetic, _prime, _seed

REPO = HERE.parents[1]
BASE = "c79c37c21dc996ef141868e64eb5f110ba3c55bb"
ROOTS = (19, 7, 11, 31, 13, 3, 5, 17)
EXCLUDED = {(11, 16), (11, 6), (19, 30)}
BOUND = 10**2400
SEVEN = "Research/Dec02Frontier2400/SevenDomains/"
INPUTS = {
    "ledger": ("StudyDec02/OpenFrontier.json", "28b567c3d407547f85b491d769a3d0b08cb35f6f68500313c675185aed30eeaa"),
    "fibers": ("Research/CrossKeys2400/ReplayExactUnion.json", "8daaf3839405ed3501f4987691e31dd6c24c997ee2588ff6d4b8e01345a6e2c6"),
    "old7": (SEVEN + "ResidualOld80Optional.json", "ab00a47d02487ab0fd56e9d8a851b17ad4dcaa659ae0e19110478116ab64c116"),
    "new7": (SEVEN + "ResidualAfterOptional358.json", "dd6fdc4e821cb38b375dcf608d048a84fb8b59ab90a875ced38b2ab36a18683c"),
    "domains7": (SEVEN + "Domains.json", "46411fc32a9368db0b872e52a0a05d0ff9427ca42bda9bda984ee67a5dceb176"),
    "frozen7": ("Research/GeminiMorning2400/Key7x12/Residual4.json", "e6d4d5403d4ccaf2af95ac2c72e3de5e168b49663e83a1551310fb5f1dadafd1"),
    "three6": ("Research/FlashOvernight2400/Keys3/Residual36.json", "70368808477d0e2754db31258977861867fb474387e8e6285c42ab9780c1c0ff"),
    "late102": ("Research/DualKeyBreakthrough2400/B/36/LateHeights-102.json", "4adf2b2439aa4f4d7258e5fbdb52dc2ce000d7518afde015a84cacf2773ae4d0"),
    "late108": ("Research/DualKeyBreakthrough2400/B/36/LateHeights-108.json", "a886a6995dde29ddde4a0235c8461920c845dee84a00ac291c3b18d2c33687ce"),
    "three12": ("Research/FlashOvernight2400/Keys3/Residual312.json", "47268f627cc872d1ba136de5b057c4d6625c0ed31b3848d58d9ac6872b842e77"),
    "nineteen46": ("Research/Dec02Frontier2400/NineteenDomains/Q10RowCoverage.json", "372bb506add1b498c8b03fa6244ff42aee1d82836179bcf29867abf49ba60d4b"),
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def load(repo, identifier):
    name, digest = INPUTS[identifier]
    raw = (repo / name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == digest, f"frozen input changed: {name}")
    return json.loads(raw)


def sig(p, e):
    return (p**(e + 1) - 1) // (p - 1)


def ledger(repo):
    data = load(repo, "ledger")
    keys = {tuple(map(int, k.split(","))): tuple(v) for k, v in data["KeyToShards"].items()}
    require(len(keys) == data["distinctKeys"] and len(data["ShardRemainders"]) == data["open"],
            "ledger summary mismatch")
    for (p, e), shards in keys.items():
        require(p in ROOTS and e > 0 and shards and len(set(shards)) == len(shards), "invalid key")
        require(all(name.startswith(f"P{p}_") for name in shards), "shard-root mismatch")
    # ShardRemainders entries are keyed by shard; parse the inverse strictly.
    for name, exponents in data["ShardRemainders"].items():
        p = int(name.split("_")[0][1:])
        require(isinstance(exponents, list), f"invalid shard row {name}")
        require(sorted(map(tuple, exponents)) == sorted((q, e) for (q, e), ss in keys.items() if p == q and name in ss),
                f"inconsistent ledger at {name}")
    require({s for ss in keys.values() for s in ss} == set(data["ShardRemainders"]), "unknown shard edge")
    return keys


@dataclass(frozen=True)
class Query:
    key: tuple[int, int]
    shards: tuple[str, ...]
    scope: str
    source: str
    rows: tuple[tuple[int, int], ...]
    bans: tuple[int, ...]
    note: str = ""
    explicit_axes: tuple[int, ...] = ()

    @property
    def supported(self):
        return all(p < 2**64 for p, _ in self.rows)

    def seed(self, *, registry=None):
        require(self.supported or (registry is not None and all(registry(p) for p, _ in self.rows)),
                "large prime needs an offline primality certificate")
        text = "V22SEED1\nbound 2400\n" + "".join(f"exact {p} {e}\n" for p, e in self.rows)
        text += "".join(f"ban {p}\n" for p in self.bans)
        if registry is None:
            _, state = _seed(text)
        else:
            _, state = _seed(text, registry=registry)
        for i, (p, _) in enumerate(self.rows[1:], 1):
            emitted = prod(sig(q, f) for q, f in self.rows[:i])
            require(emitted % p == 0 or p in self.explicit_axes, f"unattached axis {p}")
        require(not _arithmetic(state).conflict, "frozen query has contradictory premises")
        return text


def open_queries(repo=REPO):
    keys = ledger(repo)
    result = {}

    def add(identifier, key, scope, source, rows, extra=(), note="", explicit_axes=()):
        if key not in keys or key in EXCLUDED:
            return
        rows = tuple(map(tuple, rows))
        require(rows[0] == key and len({p for p, _ in rows}) == len(rows), "wrong exact scope")
        bans = tuple(sorted(set(ROOTS[:ROOTS.index(key[0])]) | set(extra)))
        for p, e in rows:
            require(p > 2 and p not in bans and e > 0, f"inconsistent exact row {identifier}")
        query = Query(key, keys[key], scope, INPUTS.get(source, (source,))[0], rows, bans, note, explicit_axes)
        require(identifier not in result, "duplicate query")
        if query.supported:
            # Validate MR64 states at import; the same checks run after an
            # explicit registry authenticates large exact states on use.
            query.seed()
        result[identifier] = query

    for key in sorted(keys.keys() - EXCLUDED):
        add(f"{key[0]}x{key[1]}", key, "exact-key", "ledger", (key,))

    for item in load(repo, "fibers")["keys"]:
        key = tuple(item["key"])
        if key not in {(11, 4), (13, 4)}:
            continue
        pivot = {(11, 4): 3221, (13, 4): 30941}[key]
        require(_prime(pivot) and sig(*key) % pivot == 0, "invalid first-fiber pivot")
        left = item["remaining"]
        require(len(left) == len(set(left)) == item["initial"] - item["after"]
                and not set(left) & set(item["new"]), "fiber coverage bookkeeping drift")
        for e in left:
            add(f"{key[0]}x4.f{e}", key, "first-fiber", "fibers", (key, (pivot, e)))

    root7 = (7, 12)
    q = sig(*root7)
    for source, pivot_data in (("old7", load(repo, "frozen7")["remaining"]),
                               ("new7", load(repo, "domains7")["records"])):
        cells = load(repo, source)
        require(sum(map(len, cells.values())) == (80 if source == "old7" else 711), "seven ledger drift")
        for tag, es in sorted(cells.items()):
            f, j, v = map(int, tag.split(","))
            row = pivot_data[tag]
            valid = row["exponents"] if source == "old7" else row["ordinary"] + row["Euler"]
            require(len(es) == len(set(es)) and set(es) <= set(valid), "invalid seven residual set")
            if not es:
                continue
            if not v:
                require(source == "old7" and (f, j) == (42, 2), "unexpected zero valuation scope")
                parent = (root7, (q, 42), (173, 2))
                prefix = "7x12.old7.42-2-0"
                add(prefix, root7, "parent-prefix", source, parent, (3,),
                    "Fourth axis v_3(N)=0, so 3 (not 5) is banned.")
                for h in es:
                    add(f"{prefix}.h{h}", root7, "residual-cell", source,
                        (*parent, (row["pivot"], h)), (3,))
                continue
            t = 173 if f == 42 else sig(q, 12) // 13
            s = 3 if f == 42 else 3453283
            parent = (root7, (q, f), (t, j), (s, v))
            # For f=12, the secondary t emission supplies 3; v_3>=2 by
            # Euler parity. For f=42, 3^v is already in the parent.
            require((s == 3 and v >= 2) or sig(t, j) % 3 == 0, "cannot derive presence of 3")
            require(sig(*root7) * sig(3, 2) * 6 > 2 * 7**12 * 3**2 * 5, "cannot derive ban 5")
            prefix = f"7x12.{source}.{tag.replace(',', '-')}"
            add(prefix, root7, "parent-prefix", source, parent, (5,),
                "Wider parent query: includes old exclusions and its residual; 3-adic axis is conditional.",
                explicit_axes=(3,))
            pivot = row["pivot"]
            for h in es:
                add(f"{prefix}.h{h}", root7, "residual-cell", source, (*parent, (pivot, h)), (5,),
                    explicit_axes=(3,))

    for key, source in (((3, 6), "three6"), ((3, 12), "three12")):
        data = load(repo, source)
        require(tuple(data["key"]) == key, "wrong root-three ledger")
        for tag, branch in data["branches"].items():
            prefix = f"3x{key[1]}.{tag}"
            add(prefix, key, "residual-prefix", source, branch["rows"],
                note="Exact rows only; does not assume bounds or Euler return ranges from the source ledger.")
            if (key, tag) not in {((3, 6), "B2-102"), ((3, 6), "B2-108")}:
                continue
            height = int(tag.split("-")[1])
            residual = data["residual"][tag + "_alpha_ge5"]
            pairs = list(map(tuple, residual["exact_high_alpha_pairs"]))
            late = load(repo, f"late{height}")
            require(set(pairs) == {(int(a), q) for a, qs in late.items() for q in qs}
                    and len(pairs) == len(set(pairs)) == (13 if height == 102 else 6)
                    == residual["exact_high_alpha_pair_count"], "high Euler pair ledger mismatch")
            for a, q in pairs:
                require(a > 225 and a % 4 == q % 4 == 1 and _prime(q), "invalid high Euler pair")
                add(f"{prefix}.q{q}.a{a}", key, "euler-pair", source,
                    (*branch["rows"], (q, a)), explicit_axes=(q,),
                    note="Pinned exact Euler pair; not a whole prefix or a new first fiber.")

    key = (31, 268)
    add("31x268.f102", key, "first-fiber", "Research/Dec02Frontier2400/Readme.md", (key, (3229, 102)),
        note="All Euler positions and exponents, not the narrower remaining return windows.")

    key = (19, 46)
    data = load(repo, "nineteen46")
    require(sum(map(len, data["remaining"].values())) == data["remaining_count"] == 905,
            "q^10 projection count mismatch")
    q = sig(*key)
    a = 4098026841288271
    require(sig(q, 10) % (23*a) == 0 and _prime(a), "invalid q^10 factors")
    for f, hs in data["remaining"].items():
        require(len(hs) == len(set(hs)), "duplicate q^10 exponent")
        for h in hs:
            add(f"19x46.q10.f{f}.h{h}", key, "residual-cell", "nineteen46",
                (key, (q, 10), (a, int(f)), (23, h)), note="Requires offline ECPP for the first pivot.")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=REPO)
    cmd = parser.add_subparsers(dest="command", required=True)
    listing = cmd.add_parser("list")
    listing.add_argument("--prefix", default="")
    listing.add_argument("--supported", action="store_true")
    seed = cmd.add_parser("seed")
    seed.add_argument("id")
    seed.add_argument("--registry", type=Path, help="offline ECPP registry for a large pivot")
    args = parser.parse_args()
    queries = open_queries(args.repo.resolve())
    if args.command == "seed":
        query = queries.get(args.id)
        if not query:
            parser.error("unknown or excluded query ID")
        if args.registry:
            from BigPrime import load_registry
            print(query.seed(registry=load_registry(args.registry)), end="")
        else:
            print(query.seed(), end="")
    else:
        for name, query in queries.items():
            if name.startswith(args.prefix) and (query.supported or not args.supported):
                print(json.dumps({"id": name, "key": query.key, "shards": query.shards,
                                  "scope": query.scope, "source": query.source, "supported": query.supported,
                                  "rows": [[str(p), e] for p, e in query.rows], "bans": query.bans,
                                  "note": query.note}, ensure_ascii=True, separators=(",", ":")))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from None
