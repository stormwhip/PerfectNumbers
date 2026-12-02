"""Opt-in cold replay for exact historical V22 first-fiber queries.

This is not a V22 tree operator. Use ``replay_first_fiber(seed, packet)`` or
``python -I -S -B Research/ProofTreeV22/History.py --packet 11x4-fast seed.txt``.
The seed must be the canonical two-row fiber at bound 2400, not an exact key,
parent, or differently restricted query. The returned report covers only the
requested fiber. On-disk receipts and historical coverage counts are not
accepted as proof. The selected packet (including its inline prime proofs) is
replayed in a fresh stdlib Python process on each call.
"""
from __future__ import annotations

import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Verify import MAX_BYTES, State, _arithmetic, _load, _seed, _split

REPO = HERE.parents[1]
CROSS = "Research/CrossKeys2400/"
PRIOR = "Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json"
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
BOUND = 10**2400
PACKETS = {
    "11x4-fast": (11, 3221, "FiberPacket11x4Fast.json.gz",
                   "7e0171bca5b2ec3a88b47bca142db0b7b973fe37cdbe9c4c895da309429aaedc"),
    "11x4": (11, 3221, "FiberPacket11x4.json.gz",
              "8ca9b08fbb470bf5ec537a48a96724ff3a938ac762bb71684892dca5510c4086"),
    "13x4": (13, 30941, "FiberPacket13x4.json.gz",
              "2890a70b7edaf7369ec005bc09f5ef4e8c1469638a33985a747badb568997a66"),
}
# LF-normalized SHA-256 for the selected replay's source dependency chain.
# The prior table restricts historical claim eligibility; its old accepted
# entries are deliberately not exported as proved fibers by this adapter.
DEPENDENCIES = {
    CROSS + "Verify.py": "722eadd7134568a6472d0ea90524fbcbb31a04a7996d427a8595f08330895e6c",
    PRIOR: "bf6fe83d89c3c7a49f2d679f82526ae79f6e0926fea2781569b722e04c20fabd",
    "Research/Session20261126/PivotCheck.py": "c11c8083a1dda795ecbdb86ab5b55e4c402250d8968edc118c14b35a67a9030d",
    "Research/AstraFinalAfternoon2400/ElevenThirteen/Coverage.py": "97483550420313e11a2eab6f8859c3d5f32142bc0f87d8627670bb2813adac40",
    "Research/Nov25/Compose/Compose.py": "d59d3f61d5d4035efb740d512967ba8cb8fd0a4964b4fb70009049ec4c4868ca",
    "Research/NightLowRoute/Release/ForestReplay.py": "6d814d53da26c446244eed7736c9d54421dc601084275247f8a737a91187dba1",
    "Research/RootFiveNext/PrimeCheck.py": "2407b0df2a006ba8b95ca7b548206a6570dff47cb090f501c4dfeaed1f408fe8",
    "Research/NightSevenForest/Release/PrimeCheck.py": "2407b0df2a006ba8b95ca7b548206a6570dff47cb090f501c4dfeaed1f408fe8",
}


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _scope(seed, packet):
    _require(packet in PACKETS, "unknown historical packet ID")
    p, q, _, _ = PACKETS[packet]
    bound, state = _seed(seed)
    bans = frozenset(ORDER[:ORDER.index(p)])
    exact = dict(state.exact)
    _require(bound == BOUND and state.ban == bans and not state.present
             and set(exact) == {p, q} and exact[p] == 4,
             "historical packet requires the matching canonical first-fiber seed at bound 2400")
    parent = State(((p, 4),), frozenset(), bans)
    ar = _arithmetic(parent)
    _require(not ar.conflict and ar.d % q == 0 and not _arithmetic(state).conflict,
             "historical pivot is not compulsory or the requested child is contradictory")
    _require(state in _split(parent, ar, q, bound), "requested fiber is not eligible for the exact split")
    return p, q, exact[q], sorted(bans)


def _read_pinned(relative, digest, *, text=False):
    path = REPO / relative
    _require(path.resolve() == path, f"redirected historical dependency: {relative}")
    raw = path.read_bytes()
    checked = raw.replace(b"\r\n", b"\n") if text else raw
    _require(sha256(checked).hexdigest() == digest, f"historical dependency changed: {relative}")
    return checked


def _replay(seed, packet):
    _require(__debug__, "historical verification requires assertions; do not run with -O")
    p, q, f, bans = _scope(seed, packet)
    _, _, name, digest = PACKETS[packet]
    raw = _read_pinned(CROSS + name, digest)
    inputs = {path: _read_pinned(path, sha, text=True) for path, sha in DEPENDENCIES.items()}
    doc = json.loads(gzip.decompress(raw))
    _require(doc["key"] == [p, 4] and str(f) in doc["claims"],
             "historical packet does not offer the requested exact fiber")
    prior = json.loads(inputs[PRIOR])[f"{p}:4"]
    # Historical modules use fixed relative imports. Stage only the checked
    # dependencies, so shadow modules, old bytecode and archive auto-discovery
    # cannot supply a different verifier or undocumented data.
    with TemporaryDirectory(prefix=".v22-history-", dir=REPO) as directory:
        staged = Path(directory)
        for relative, data in inputs.items():
            destination = staged / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
        spec = spec_from_file_location("_v22_crosskeys", staged / (CROSS + "Verify.py"))
        checker = module_from_spec(spec)
        spec.loader.exec_module(checker)
        checker.bind(staged)
        _require(checker.PIVOTS[(p, 4)] == q and tuple(checker.ORDER) == ORDER and checker.B == BOUND,
                 "historical checker and V22 disagree on the proof scope")
        checked = checker.check_packet(doc, prior, allow_partial=False)
    # Never consume `old_complete`, `remaining`, `total_complete`, or `full_key`:
    # some of their inputs are bookkeeping and were not arithmetically replayed.
    _require(tuple(checked["key"]) == (p, 4) and f in checked["new_complete"]
             and f in checked["proofs"] and not checked["partial_fibers"],
             "historical replay did not prove the requested whole first fiber")
    return _proved_scope(p, q, f, bans, name, digest)


def _proved_scope(p, q, f, bans, name, digest):
    return {"status": "PROVED", "scope": "first-fiber", "bound_digits": 2400,
            "exact": [[p, 4], [q, f]], "bans": bans, "present": [],
            "packet": CROSS + name, "packet_sha256": digest, "dependencies": DEPENDENCIES}


def replay_first_fiber(seed: str, packet: str, *, timeout: int = 1800) -> dict:
    """Return checked proof metadata for exactly ``seed``, or raise on failure."""
    p, q, f, bans = _scope(seed, packet)
    _, _, name, digest = PACKETS[packet]
    _require(type(timeout) is int and 0 < timeout <= 1800, "invalid historical replay timeout")
    # Keep legacy module names out of the V22 process.
    completed = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-X", "int_max_str_digits=0",
         str(Path(__file__).resolve()), "--packet", packet, "--worker"],
        input=seed.encode("ascii"), capture_output=True, cwd=REPO, timeout=timeout,
    )
    if completed.returncode:
        detail = completed.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"historical replay failed: {detail or completed.returncode}")
    report = json.loads(completed.stdout)
    _require(report == _proved_scope(p, q, f, bans, name, digest),
             "historical replay returned a mismatched proof scope")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", nargs="?", type=Path)
    parser.add_argument("--packet", choices=PACKETS, required=True)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if bool(args.seed) == args.worker:
        parser.error("supply a seed file")
    try:
        report = (_replay(sys.stdin.buffer.read(MAX_BYTES + 1).decode("ascii"), args.packet)
                  if args.worker else replay_first_fiber(_load(args.seed), args.packet))
        print(json.dumps(report, sort_keys=True))
    except (AssertionError, KeyError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        raise SystemExit(f"INVALID: {error}") from None


if __name__ == "__main__":
    main()
