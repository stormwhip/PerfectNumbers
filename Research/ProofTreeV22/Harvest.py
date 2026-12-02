#!/usr/bin/env python3
"""Harvest offline V22 factor candidates from explicitly selected history.

    python -B Research/ProofTreeV22/Harvest.py --seed query.txt --emit mr64
    python -B Research/ProofTreeV22/Harvest.py --seed query.txt --emit registry
    python -B Research/ProofTreeV22/Harvest.py --seed query.txt --near-tail 2 --emit report

One process, no network, no writes. Packet forest edges suggest where to look;
only exact sigma divisibility supplies a match. Near rows are guesses, NOT
new exact premises or coverage. ECPP chains are replayed via BigPrime before
emission, and the consumer must replay them again. No historical closure,
primality flag, or claimed owner edge is imported as proof.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
import gzip
import json
from pathlib import Path
import re
import sys

import BigPrime
import Verify
from FactorIndex import cache_text

REPO = Path(__file__).resolve().parents[2]
RESEARCH = "Research/"
SEVEN = RESEARCH + "Dec02Frontier2400/SevenDomains/"
CROSS = RESEARCH + "CrossKeys2400/"
NINETEEN = RESEARCH + "Dec02Frontier2400/NineteenDomains/"
PACKETS = (
    RESEARCH + "Night2400/C11/DeepLeaves.json.gz",
    SEVEN + "CompactAtom.json.gz", SEVEN + "AdaptiveShort3a.json.gz",
    SEVEN + "Public72H10.json.gz", SEVEN + "Support66Euler.json.gz",
    SEVEN + "ForestWave2.json.gz",
    CROSS + "FiberPacket11x4Fast.json.gz", CROSS + "FiberPacket13x4.json.gz",
    CROSS + "FiberPacket11x16.json.gz", CROSS + "FiberPacket11x18.json.gz",
    NINETEEN + "Q10Eighteen.json.gz", NINETEEN + "Q10RowPrimeChains.json",
)
MAX_PACKET_BYTES = 2_000_000
MAX_PACKET_GZIP_BYTES = 600_000
MAX_ROW_BITS = 160_000
MAX_SCANNED_ROWS = 512
MAX_SEEDS = 64
DECIMAL = re.compile(r"[1-9][0-9]*\Z", re.ASCII)
PRIME_LIST_FIELDS = {"roots", "witness", "primes", "small", "aux_roots", "present", "absent", "ban"}
EDGE_FIELDS = {"edges", "owners", "edgebook", "base_edges", "aux_owners"}


@dataclass
class Candidates:
    small: set[int] = field(default_factory=set)
    chains: dict[int, list[list]] = field(default_factory=dict)
    children: dict[int, set[int]] = field(default_factory=lambda: defaultdict(set))


def candidate(v) -> int | None:
    if type(v) is str and len(v) <= BigPrime.MAX_DIGITS and DECIMAL.fullmatch(v):
        v = int(v)
    if type(v) is int and v > 2 and v % 2 and v.bit_length() <= BigPrime.MAX_BITS:
        return v
    return None


def _read_packet(path: Path):
    if path.suffix == ".gz":
        if path.stat().st_size > MAX_PACKET_GZIP_BYTES:
            raise ValueError(f"oversized packet archive: {path}")
        opener = gzip.open
    else:
        opener = open
    with opener(path, "rb") as stream:
        raw = stream.read(MAX_PACKET_BYTES + 1)
    if len(raw) > MAX_PACKET_BYTES:
        raise ValueError(f"oversized packet JSON: {path}")
    return json.loads(raw)


def collect_candidates(repo: Path = REPO) -> Candidates:
    """Read only PACKETS. Do not scan folders or accept historical labels."""
    pool = Candidates()

    @lru_cache(maxsize=32768)
    def is_small_prime(p):
        return p < BigPrime.MR_LIMIT and BigPrime.prime64(p)

    def label(raw):
        p = candidate(raw)
        if p is not None and is_small_prime(p):
            pool.small.add(p)
        return p

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "ecpp" and isinstance(v, dict):
                    for raw, rows in v.items():
                        p = candidate(raw)
                        if (p is not None and p >= BigPrime.MR_LIMIT and type(rows) is list
                                and rows and len(rows) <= BigPrime.MAX_LEVELS):
                            variants = pool.chains.setdefault(p, [])
                            if rows not in variants and len(variants) < 3:
                                variants.append(rows)
                elif k in PRIME_LIST_FIELDS and isinstance(v, list):
                    for raw in v:
                        label(raw)
                elif k in EDGE_FIELDS and isinstance(v, list):
                    for pair in v:
                        if type(pair) is list and len(pair) == 2:
                            a, b = map(label, pair)
                            if a is not None and b is not None:
                                pool.children[b].add(a)  # historical [child, owner]
                elif k in {"rows", "atoms"} and isinstance(v, list):
                    for row in v:
                        if type(row) is list and len(row) == 2:
                            label(row[0])
                elif k in {"p", "pivot", "axis", "z"}:
                    label(v)
                elif isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                if isinstance(v, (dict, list)):
                    walk(v)

    for rel in PACKETS:
        walk(_read_packet(Path(repo) / rel))
    return pool


@dataclass
class Match:
    seed: int
    kind: str
    p: int
    e: int
    valuation: int

    def as_json(self):
        return {"seed": self.seed, "kind": self.kind, "p": str(self.p),
                "e": self.e, "valuation": self.valuation}


@dataclass
class HarvestResult:
    small: set[int]
    chains: dict[str, list]
    matches: dict[int, list[Match]]
    skipped: list[dict]

    def registry(self):
        return {"schema": "V22ECPP1", "ecpp": self.chains}

    def report(self):
        return {"schema": "V22HARVEST1", "mr64": [str(p) for p in sorted(self.small)],
                "ecpp": list(self.chains), "skipped_rows": self.skipped,
                "matches": {str(n): [m.as_json() for m in self.matches[n]]
                            for n in sorted(self.small | {int(n) for n in self.chains})}}


def _encoded_chains(rows):
    return [[str(v) for v in row[:4]] + [[str(v) for v in row[4]]] for row in rows]


def harvest(seeds, pool: Candidates, *, near_tail: int = 0, near_bases: int = 8,
            max_chains: int = BigPrime.MAX_SUBJECTS) -> HarvestResult:
    """Match seed texts, then optionally the first WIDTH legal exponents per parity.

    Near bases come from present primes and newly forced, certified divisors of
    direct rows; bans and already-exact bases are excluded. Nonrecursive. Seed
    indexes in the report are zero-based, in input order. ECPP ranking prefers
    direct matches, then lower bit length then numeric value. Candidate sets
    obtained solely from packet data never determine a proof or branch domain.
    """
    if not (0 <= near_tail <= 4 and 0 <= near_bases <= 32
            and 0 <= max_chains <= BigPrime.MAX_SUBJECTS):
        raise ValueError("out-of-range harvest limits")
    checked: dict[int, list | None] = {}
    # Limit serial ECPP work including missing/invalid variants and seed checks.
    attempts = 0
    attempt_cap = 2 * BigPrime.MAX_SUBJECTS

    def prove(p):
        nonlocal attempts
        if p < BigPrime.MR_LIMIT:
            return BigPrime.prime64(p)
        if p not in checked:
            checked[p] = None
            for rows in pool.chains.get(p, ()):
                if attempts >= attempt_cap:
                    break
                attempts += 1
                try:
                    if BigPrime.certify_ecpp(p, rows):
                        checked[p] = _encoded_chains(rows)
                        break
                except (ValueError, TypeError, ArithmeticError):
                    continue
        return checked[p] is not None

    matches = defaultdict(list)
    direct_totals: dict[int, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    skipped = []
    row_cache = {}
    all_labels = sorted(pool.small | set(pool.chains))

    def scan(seed_id, kind, p, e):
        if p.bit_length() * (e + 1) > MAX_ROW_BITS:
            reason = "row_bits"
        elif (p, e) not in row_cache and len(row_cache) >= MAX_SCANNED_ROWS:
            reason = "row_count"
        else:
            reason = None
        if reason:
            skipped.append({"seed": seed_id, "kind": kind, "p": str(p), "e": e, "reason": reason})
            return
        if (p, e) not in row_cache:
            sigma = (pow(p, e + 1) - 1) // (p - 1)
            found = []
            preferred = pool.children.get(p, ())
            labels = list(sorted(preferred)) + [n for n in all_labels if n not in preferred]
            for n in labels:
                if n > sigma or sigma % n:
                    continue
                if n >= BigPrime.MR_LIMIT and n not in pool.chains:
                    continue
                if n < BigPrime.MR_LIMIT and n not in pool.small:
                    continue
                v, rem = 0, sigma
                while rem % n == 0:
                    v += 1
                    rem //= n
                found.append((n, v))
            row_cache[p, e] = found
        for n, v in row_cache[p, e]:
            matches[n].append(Match(seed_id, kind, p, e, v))
            if kind == "exact":
                direct_totals[seed_id][n] += v

    states = []
    for i, text in enumerate(seeds):
        if i >= MAX_SEEDS:
            raise ValueError(f"at most {MAX_SEEDS} seeds per harvest")
        bound, state = Verify._seed(text, registry=prove)
        states.append((bound, state))
        for p, e in state.exact:
            scan(i, "exact", p, e)
    if not states:
        raise ValueError("at least one seed is required")

    def emit(chains, subject):
        if len(chains) >= max_chains or not prove(subject):
            return
        n = str(subject)
        chains[n] = checked[subject]
        # Ensure the JSON remains loadable by the receiving strict registry.
        if len(json.dumps({"schema": "V22ECPP1", "ecpp": chains}, separators=(",", ":"))) + 1 > BigPrime.MAX_FILE_BYTES:
            del chains[n]

    def rank(subject):
        return subject.bit_length(), subject

    chains = {}
    for subject in sorted((n for n in matches if n >= BigPrime.MR_LIMIT), key=rank):
        if len(chains) >= max_chains:
            break
        emit(chains, subject)

    if near_tail and near_bases:
        for i, (bound, state) in enumerate(states):
            totals = direct_totals[i]
            eligible = (state.present | totals.keys()) - set(dict(state.exact)) - state.ban
            used = 0
            for p in sorted(eligible, key=lambda n: (n not in state.present, not bool(pool.children.get(n)), *rank(n))):
                if used >= near_bases:
                    break
                # New large bases need both their proof and an independently
                # established live divisibility. Explicit present bases passed _seed.
                if p >= BigPrime.MR_LIMIT and p not in state.present and str(p) not in chains:
                    continue
                used += 1
                lo = max(1, totals.get(p, 0))
                even = lo + lo % 2
                exponents = [even + 2*j for j in range(near_tail)]
                if not state.euler and p % 4 == 1:
                    odd = lo + (1-lo) % 4
                    exponents.extend(odd + 4*j for j in range(near_tail))
                for e in sorted(exponents):
                    if e <= Verify.MAX_EXP and e * (p.bit_length()-1) <= bound.bit_length():
                        scan(i, "near", p, e)
        for subject in sorted((n for n in matches if n >= BigPrime.MR_LIMIT and str(n) not in chains), key=rank):
            if len(chains) >= max_chains:
                break
            emit(chains, subject)

    return HarvestResult({n for n in matches if n in pool.small and BigPrime.prime64(n)},
                         chains, dict(matches), skipped)


def main(argv=None) -> int:
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--repo", type=Path, default=REPO)
    cli.add_argument("--seed", type=Path, required=True, action="append", help="seed file, or - for stdin once")
    cli.add_argument("--near-tail", type=int, default=0, help="try 0–4 exponents per admissible parity")
    cli.add_argument("--near-bases", type=int, default=8)
    cli.add_argument("--max-chains", type=int, default=BigPrime.MAX_SUBJECTS,
                     help="registry subject cap (0–128); direct matches take priority")
    cli.add_argument("--emit", choices=("mr64", "registry", "report"), default="report")
    args = cli.parse_args(argv)
    try:
        if len(args.seed) > MAX_SEEDS:
            raise ValueError(f"at most {MAX_SEEDS} seeds per harvest")
        if args.seed.count(Path("-")) > 1:
            raise ValueError("stdin can only supply one seed")

        def load_seed(path):
            if path == Path("-"):
                return sys.stdin.buffer.read(Verify.MAX_BYTES + 1).decode("ascii")
            with path.open("rb") as stream:
                return stream.read(Verify.MAX_BYTES + 1).decode("ascii")

        max_chains = 0 if args.emit == "mr64" and not args.near_tail else args.max_chains
        result = harvest((load_seed(path) for path in args.seed), collect_candidates(args.repo),
                         near_tail=args.near_tail, near_bases=args.near_bases, max_chains=max_chains)
        if args.emit == "mr64":
            sys.stdout.write(cache_text(result.small))
        else:
            print(json.dumps(result.registry() if args.emit == "registry" else result.report(),
                             separators=(",", ":")))
    except (OSError, ValueError, RecursionError) as exc:
        cli.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
