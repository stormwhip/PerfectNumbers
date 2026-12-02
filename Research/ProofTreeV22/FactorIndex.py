#!/usr/bin/env python3
"""Offline V22 sigma-row index and factor-hint adapter (stdlib only).

    python -B Research/ProofTreeV22/FactorIndex.py --seed first.txt --seed-case '31,2' 'f=4' second.txt --repo-cache
    python -B Research/ProofTreeV22/FactorIndex.py --seed first.txt --source hints.txt --repo-cache --emit-hints matched
    python -B Research/ProofTreeV22/FactorIndex.py --repo-cache --emit-hints all

Outputs go to stdout. A V22 seed defines a hypothetical state, not a proven
branch or an exhaustive cover. Keys and slices are opaque labels. C denotes
one row's exact residual, not a product of rows or a claim of independence.
Index keys depend on the chosen trial limit and candidates; they are not
stable proof identifiers. Bound is retained as a state parameter, not used
as an arithmetic cut. The index does not authorize closing a branch.

C++ cache wire format: ASCII text, one canonical odd uint64 prime per line,
no header, ascending and unique on output. Consumers MUST recheck exact
integer divisibility against the live row and independently verify primality.
Neither the file nor Ochem/Cunningham labels certify any proof step.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from math import isqrt
from pathlib import Path
import re
import sys
from typing import Iterable

U64 = 1 << 64
MAX_BOUND = 2400
MAX_EXPONENT = 6000
MAX_SEED_BYTES = 32_000_000
MAX_SEED_ROWS = 2048
MAX_SEED_EXACT = 64
MAX_TRIAL_LIMIT = 1_000_000
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
BANK = (Path(__file__).resolve().parents[1] / "AstraFinalAfternoon2400"
        / "OvernightEvidenceAudit" / "Bank")
DECIMAL = re.compile(r"[1-9][0-9]*\Z")


@lru_cache(maxsize=8192)
def is_prime64(n: int) -> bool:
    """Deterministic Miller–Rabin for 0 <= n < 2**64; false outside domain."""
    if not 2 <= n < U64:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def positive_decimal(token: str) -> int:
    if not DECIMAL.fullmatch(token):
        raise ValueError(f"expected a positive canonical decimal, got {token!r}")
    value = 0
    for i in range(0, len(token), 500):
        chunk = token[i:i + 500]
        value = value * 10**len(chunk) + int(chunk)
    return value


def decimal(n: int) -> str:
    """Render a positive bigint without changing Python's process-wide limit."""
    if n.bit_length() < 2000:
        return str(n)
    chunks = []
    while n >= 10**500:
        n, rem = divmod(n, 10**500)
        chunks.append(f"{rem:0500d}")
    return str(n) + "".join(reversed(chunks))


@dataclass(frozen=True)
class Seed:
    bound: int
    exact: tuple[tuple[int, int], ...]
    present: tuple[int, ...]
    ban: tuple[int, ...]

    def canonical_text(self) -> str:
        return "\n".join([
            "V22SEED1", f"bound {self.bound}",
            *(f"exact {p} {e}" for p, e in sorted(self.exact)),
            *(f"present {p}" for p in sorted(self.present)),
            *(f"ban {p}" for p in sorted(self.ban)),
        ]) + "\n"


@dataclass(frozen=True)
class SeedCase:
    seed: Seed
    key: str = "-"
    slice: str = "-"


def parse_seed(text: str, registry=None) -> Seed:
    """Read V22SEED1. Unproved primes are rejected; an explicit registry may prove larger bases."""
    if len(text) > MAX_SEED_BYTES or not text.isascii():
        raise ValueError("seed must be ASCII and within the input size cap")
    lines = text.replace("\r\n", "\n").removesuffix("\n").split("\n")
    if lines[0] != "V22SEED1":
        raise ValueError("missing V22SEED1 header")
    if len(lines) - 1 > MAX_SEED_ROWS:
        raise ValueError("seed exceeds maximum row count")

    def bounded(token: str, limit: int) -> int:
        if len(token) > len(str(limit)) or not DECIMAL.fullmatch(token) or int(token) > limit:
            raise ValueError(f"expected a canonical decimal in [1, {limit}]")
        return int(token)

    exact: dict[int, int] = {}
    present: set[int] = set()
    ban: set[int] = set()
    odd_seen = False
    if len(lines) < 2:
        raise ValueError("missing bound")
    for line_no, line in enumerate(lines[1:], 2):
        try:
            if any(ord(c) < 32 and c != "\t" or ord(c) == 127 for c in line):
                raise ValueError("invalid seed whitespace or control character")
            if not (fields := line.split()):
                raise ValueError("blank seed line")
            tag, *tokens = fields
            if line_no == 2:
                if tag != "bound" or len(tokens) != 1:
                    raise ValueError("seed must begin with bound <digits>")
                bound = bounded(tokens[0], MAX_BOUND)
                continue
            if tag not in {"exact", "present", "ban"}:
                raise ValueError(f"unknown or misplaced field {tag!r}")
            if len(tokens) != (2 if tag == "exact" else 1):
                raise ValueError(f"wrong field count for {tag}")
            p = positive_decimal(tokens[0]) if len(tokens[0]) <= 2467 else 0
            if p < 3 or p % 2 == 0 or p.bit_length() > 8192 or not (
                    is_prime64(p) if p < U64 else registry is not None and registry(p)):
                raise ValueError(f"{tag} base must be a proved odd prime")
            target = {"exact": exact, "present": present, "ban": ban}[tag]
            if p in target:
                raise ValueError(f"duplicate {tag} base {p}")
            if tag == "exact":
                e = bounded(tokens[1], MAX_EXPONENT)
                if e % 2:
                    if odd_seen or p % 4 != 1 or e % 4 != 1:
                        raise ValueError("illegal exact Euler prime or exponent")
                    odd_seen = True
                exact[p] = e
                if len(exact) > MAX_SEED_EXACT:
                    raise ValueError("seed exceeds maximum exact row count")
            else:
                target.add(p)
        except ValueError as exc:
            raise ValueError(f"line {line_no}: {exc}") from exc
    if exact.keys() & present:
        raise ValueError("an exact base cannot also be listed as present")
    return Seed(bound, tuple(sorted(exact.items())), tuple(sorted(present)),
                tuple(sorted(ban)))


def read_hints(text: str) -> set[int]:
    """Read one positive decimal candidate per line; blank lines ignored."""
    candidates = set()
    for line_no, line in enumerate(text.splitlines(), 1):
        if line.strip():
            try:
                n = positive_decimal(line.strip())
                if n <= 1:
                    raise ValueError("a factor candidate must be > 1")
                candidates.add(n)
            except ValueError as exc:
                raise ValueError(f"hint line {line_no}: {exc}") from exc
    return candidates


def read_ochem_hints(text: str) -> set[int]:
    """Read small checkfacts samples, p d f [f ...]; p,d are NOT factors."""
    candidates = set()
    for line_no, line in enumerate(text.splitlines(), 1):
        fields = line.split()
        if fields:
            try:
                values = [positive_decimal(token) for token in fields]
                if len(values) < 3 or min(values) <= 1:
                    raise ValueError("expected p d f [f ...], all > 1")
                candidates.update(values[2:])
            except ValueError as exc:
                raise ValueError(f"checkfacts line {line_no}: {exc}") from exc
    return candidates


def repo_hints() -> set[int]:
    """Harvest only numeric candidates from the two small repository dumps."""
    raw = json.loads((BANK / "RawQueryResults.json").read_text(encoding="utf-8"))
    dump = json.loads((BANK / "FactorDump.json").read_text(encoding="utf-8"))
    return {factor for factors in raw.values() for factor in factors
            if type(factor) is int and factor > 1} | {
        positive_decimal(factor["f"])
        for entry in dump["keys"].values() for fiber in entry["fibers"]
        for block in fiber["blocks"] for factor in block["factors"]
    }


def cache_text(candidates: Iterable[int]) -> str:
    """Emit the strict C++ cache format, excluding 2 and all unproved values."""
    return "".join(f"{p}\n" for p in sorted(set(candidates)) if p > 2 and is_prime64(p))


def trial_primes(limit: int) -> list[int]:
    if not 2 <= limit <= MAX_TRIAL_LIMIT:
        raise ValueError(f"trial_limit must be in [2, {MAX_TRIAL_LIMIT}]")
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[:2] = b"\x00\x00"
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            sieve[p*p::p] = b"\x00" * ((limit - p*p)//p + 1)
    return [p for p in range(2, limit + 1) if sieve[p]]


def _row(p: int, e: int, known: set[int], trial: list[int],
         trial_limit: int, rough_min: int, candidates: tuple[int, ...], registry=None) -> dict:
    sigma = (pow(p, e + 1) - 1) // (p - 1)
    rem = sigma
    extracted = []

    def peel(q: int, via: str) -> None:
        nonlocal rem
        v = 0
        while rem % q == 0:
            rem //= q
            v += 1
        if v:
            extracted.append({"p": str(q), "v": v, "via": via})

    # 2 is accounted in the row product, not reported as a prime of odd N.
    peel(2, "parity")
    for q in sorted(known):
        peel(q, "seed_prime")
    for q in trial:
        if q != 2:
            peel(q, "trial")
        if q*q > rem:
            break  # A nontrivial rem is then prime; only MR64 certifies it here.
    trial_residual = rem
    hits = []
    for q in candidates:
        if q > trial_residual:
            break
        if trial_residual % q:
            continue
        if is_prime64(q):
            hits.append({"n": str(q), "status": "prime64"})
            peel(q, "verified_hint")
        elif q >= U64:
            if registry and registry(q):
                hits.append({"n": decimal(q), "status": "ecpp_prime"})
                peel(q, "verified_ecpp_hint")
            else:
                hits.append({"n": decimal(q), "status": "unproven_large_divisor"})
    if is_prime64(rem):
        peel(rem, "prime64_residual")
    elif rem > 1 and registry and registry(rem):
        peel(rem, "ecpp_residual")
    return {"p": str(p), "e": e, "sigma": decimal(sigma),
            "factors": sorted(extracted, key=lambda item: int(item["p"])),
            "trial_limit": trial_limit, "pre_hint_residual": decimal(trial_residual),
            "hint_hits": hits, "residual": decimal(rem),
            "residual_min_prime": rough_min if rem > 1 else None,
            "residual_status": ("none" if rem == 1 else
                                "composite64" if rem < U64 else "unresolved")}


def build_index(seeds: Iterable[Seed | SeedCase], *, trial_limit: int = 1000,
                hints: Iterable[int] = (), registry=None) -> dict:
    """Build C -> state ID -> key -> slice -> exact row labels for C > 1."""
    trial = trial_primes(trial_limit)
    rough_min = trial_limit + 1
    while not is_prime64(rough_min):
        rough_min += 1
    candidates = tuple(sorted({n for n in hints if n > 1}))
    states: dict = {}
    by_residual: dict = {}
    for item in seeds:
        case = item if isinstance(item, SeedCase) else SeedCase(item)
        text = case.seed.canonical_text()
        # The Python API does not bypass checks if given a manually built Seed.
        seed = parse_seed(text, registry=registry)
        state_id = sha256(text.encode("ascii")).hexdigest()
        if state_id not in states:
            # A banned prime is still a proven prime, not a known divisor of N.
            # If it divides a sigma row we record that arithmetic only.
            known = {p for p, _ in seed.exact} | set(seed.present) | set(seed.ban)
            rows = {f"{p}^{e}": _row(p, e, known, trial, trial_limit,
                                     rough_min, candidates, registry) for p, e in seed.exact}
            states[state_id] = {"seed": text, "rows": rows, "labels": []}
        state = states[state_id]
        label = {"key": case.key, "slice": case.slice}
        if label in state["labels"]:
            continue
        state["labels"].append(label)
        for row_id, row in state["rows"].items():
            c = row["residual"]
            if c != "1":
                slices = by_residual.setdefault(c, {}).setdefault(state_id, {}).setdefault(case.key, {})
                slices.setdefault(case.slice, []).append(row_id)
    for state in states.values():
        state["labels"].sort(key=lambda label: (label["key"], label["slice"]))
    return {"format": "V22FACTORINDEX1", "states": states, "by_residual": by_residual}


def ranked_residuals(index: dict) -> list[dict]:
    """Schedule by fan-out and certified roughness; this is not a proof predicate."""
    result = []
    for block, by_state in index["by_residual"].items():
        keys = {key for by_key in by_state.values() for key in by_key}
        scopes = {(key, scope) for by_key in by_state.values() for key, slices in by_key.items() for scope in slices}
        occurrences = {(state, row) for state, by_key in by_state.items()
                       for slices in by_key.values() for rs in slices.values() for row in rs}
        rows = [index["states"][state]["rows"][row] for state, row in sorted(occurrences)]
        bits = positive_decimal(block).bit_length()
        result.append({"residual": block, "bits": bits, "states": len(by_state), "scopes": len(scopes),
                       "keys": sorted(keys), "rough_floor": max(r["residual_min_prime"] for r in rows),
                       "cost_proxy_bits": bits, "status": rows[0]["residual_status"]})
    return sorted(result, key=lambda r: (-r["scopes"], -r["states"], r["cost_proxy_bits"], r["residual"]))


def matched_hints(index: dict) -> set[int]:
    """Candidates matching a real row after seed/rough trial, before cache peeling."""
    return {positive_decimal(hit["n"]) for state in index["states"].values()
            for row in state["rows"].values() for hit in row["hint_hits"]}


def ochem_cache_text(index: dict) -> str:
    """Emit exact-row matches as sorted, unique p e+1 f records for V21.

    Composite e+1 is intentional here: V21 queries the whole sigma row, not
    the isolated cyclotomic block Phi_(e+1)(p). This is not upstream checkfacts.
    V21's loader does not verify primality itself, so recheck all output values.
    """
    matches = set()
    for state in index["states"].values():
        for row in state["rows"].values():
            p = positive_decimal(row["p"])
            d = row["e"] + 1
            if p >= U64:
                continue  # The legacy V21 wire cannot represent this base.
            if not is_prime64(p) or not 2 <= d <= MAX_EXPONENT + 1:
                raise ValueError("unsupported row in Ochem cache export")
            sigma = (pow(p, d) - 1) // (p - 1)
            for hit in row["hint_hits"]:
                factor = positive_decimal(hit["n"])
                if factor > 2 and is_prime64(factor) and sigma % factor == 0:
                    matches.add((p, d, factor))
    return "".join(f"{p} {d} {factor}\n" for p, d, factor in sorted(matches))


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--seed", type=Path, action="append", default=[])
    cli.add_argument("--seed-case", nargs=3, action="append", default=[],
                     metavar=("KEY", "SLICE", "PATH"))
    cli.add_argument("--trial-limit", type=int, default=1000)
    cli.add_argument("--registry", type=Path, help="offline V22ECPP1 data for large seed bases")
    cli.add_argument("--source", type=Path, action="append", default=[],
                     help="explicit flat list, one decimal candidate per line")
    cli.add_argument("--ochem", type=Path, action="append", default=[],
                     help="explicit small p d f [f ...] checkfacts sample")
    cli.add_argument("--rank-residuals", action="store_true", help="emit a scheduling index ordered by affected scopes")
    cli.add_argument("--repo-cache", action="store_true",
                     help="read the two small committed Ochem-derived JSON dumps")
    cli.add_argument("--emit-hints", choices=("all", "matched", "ochem-matched"),
                     help="print odd verified uint64 candidates, not JSON; matched modes require seeds; "
                          "ochem-matched prints p e+1 f for the V21 index builder")
    args = cli.parse_args(argv)
    if args.rank_residuals and args.emit_hints:
        cli.error("choose ranking or wire-format hints")
    inputs = [("-", "-", path) for path in args.seed]
    inputs.extend((key, slice_, Path(path)) for key, slice_, path in args.seed_case)
    if not inputs and args.emit_hints != "all":
        cli.error("provide --seed or --seed-case (not required with --emit-hints all)")
    try:
        registry = None
        if args.registry:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            try:
                from BigPrime import load_registry
            finally:
                sys.path.pop(0)
            registry = load_registry(args.registry)
        hints = repo_hints() if args.repo_cache else set()
        for path in args.source:
            hints.update(read_hints(path.read_text(encoding="utf-8")))
        for path in args.ochem:
            hints.update(read_ochem_hints(path.read_text(encoding="utf-8")))
        cases = []
        for key, slice_, path in inputs:
            try:
                cases.append(SeedCase(parse_seed(path.read_bytes().decode("ascii"), registry=registry), key, slice_))
            except (OSError, ValueError) as exc:
                raise ValueError(f"{path}: {exc}") from exc
        if args.emit_hints == "all":
            sys.stdout.write(cache_text(hints))
        else:
            index = build_index(cases, trial_limit=args.trial_limit, hints=hints, registry=registry)
            if args.rank_residuals:
                print(json.dumps(ranked_residuals(index), sort_keys=True, indent=2))
            elif args.emit_hints == "matched":
                sys.stdout.write(cache_text(matched_hints(index)))
            elif args.emit_hints == "ochem-matched":
                sys.stdout.write(ochem_cache_text(index))
            else:
                print(json.dumps(index, sort_keys=True, indent=2))
    except (OSError, ValueError) as exc:
        cli.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
