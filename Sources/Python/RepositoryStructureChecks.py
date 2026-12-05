#!/usr/bin/env python3
"""Verify PascalCase tracked paths and local Markdown links without external packages."""
from __future__ import annotations

from pathlib import Path
from posixpath import dirname, normpath
import re
import subprocess
import sys
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
FILE_NAME = re.compile(r"^[A-Z][A-Za-z0-9]*$")
EXTENSION = re.compile(r"^[a-z0-9]+(?:\.[a-z0-9]+)*$")
INLINE_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
REFERENCE_LINK = re.compile(r"^\s*\[[^\]]+\]:\s*(\S+)", re.MULTILINE)
PLATFORM_PARTS = {".github", "workflows", ".gitignore"}
# The ECPP loaders address these generated certificates by a truncated SHA-256
# of the decimal prime. The lowercase hash stem is part of the on-disk format.
ECPP_CERTIFICATE = re.compile(r"Research/(?:NightOrder|NightMerge)/ECPP/[0-9a-f]{24}\.json\.gz")
# Keep the published paths used by the Astra replay, ledger and frozen receipts.
# This is an exact compatibility set, not a naming rule for new packets.
ASTRA = "Research/AstraFinalAfternoon2400"
LEGACY_PACKET_PATHS = frozenset({
    f"{ASTRA}/Root808/Lattice1-227.json.gz",
    # Numeric identifiers already frozen in the published (7,18) proof replay.
    'Research/P7I00007/H12Next/scan.json',
    'Research/P7I00007/Lattice/W-4-13.jsonl.gz',
    *(f'Research/P7I00007/{family}/Tree-{support}.json'
      for family in ('H30Mixed', 'H36Next') for support in (0, 3, 5)),
    *(f'Research/P7I00007/H6Next/Trees-{support}.json' for support in ('3', '5', 'neither')),
    *(f"{ASTRA}/ElevenThirteen/Second-{key}-{first}.json.gz"
      for key, firsts in (("11-16", (10, 13, 25, 26)), ("11-18", (9,)),
                          ("11-48", (14, 24, 26, 32)), ("13-6", (124, 150)))
      for first in firsts),
    *(f"{ASTRA}/Propagation/Reserved438x12-{tag}.json.gz" for tag in (
        "10", "12-14-16-18-20-24", "26", "high2", "orbit48", "orbit48compact",
        "orbit48finalsq", "orbit48no3", "orbit48root34a", "orbit48root34b",
        "orbit48root34c", "orbit48root34d", "orbit48root34e", "orbit48root34f",
        "orbit48root34m", "orbit48sq", "orbit48sqmid", "orbit48strong",
        "orbit48strong18", "orbit48strong22", "orbit48strongextra", "orbit48strongmore",
        "orbit48strongtail", "orbit48ten", "orbit48tenfresh", "orbit48tenhard",
        "orbit48tenhard10", "orbit48tenhardfinal", "orbit48tenlow", "orbit48tennested",
        "price2", "sub2",
    )),
})

# Exact historical paths from PR #17. New files in the packet still follow
# the standard naming rules, and every Markdown link is still checked.
UNIFIED_EVENING_LEGACY = ROOT / "Records/UnifiedEveningLegacyPaths.txt"
DEC04_FRONTIER_LEGACY = ROOT / "Records/Dec04FrontierLegacyPaths.txt"
# Exact paths already published in the December 4 proof and research packets.
DEC04_PROOF_PACKET_PATHS = ROOT / "Records/Dec04ProofPacketFrozenPaths.txt"
# Exact serialized numerical case identifiers addressed by the frozen proof packets.
# No exemption for directories, Python programs, new unregistered files, or links.
CONSERVED_PACKET_NAMES = ROOT / "Records/ConservedPacketPaths.txt"

# Exact paths published by PR #21. Numeric directories and case identifiers
# are addressed by the proof packets and replay programs; renaming them would
# require migrating their frozen dependencies. No other path is exempt, and
# all local Markdown links (including those in this packet) are still checked.
FLASH_OVERNIGHT_PACKET_NAMES = ROOT / "Records/FlashOvernightFrozenPaths.txt"
DUAL_KEY_ROOT = "Research/DualKeyBreakthrough2400/"
DUAL_KEY_FROZEN_PATHS = frozenset(DUAL_KEY_ROOT + name for name in (
    "B/36/Atoms.py",
    "B/36/BindHeights-102.json",
    "B/36/BindHeights-108.json",
    "B/36/BindHeights.py",
    "B/36/Branch2.py",
    "B/36/DeepSource.py",
    "B/36/EqualCube73.py",
    "B/36/EulerHead.py",
    "B/36/EulerSmallPrice.py",
    "B/36/Exterior156.json",
    "B/36/Exterior156.py",
    "B/36/FermatJoint.py",
    "B/36/Heights-102.json",
    "B/36/Heights-108.json",
    "B/36/High156.py",
    "B/36/HighJoint-102.json",
    "B/36/HighJoint-108.json",
    "B/36/HighJoint.py",
    "B/36/HighTwo-102.json",
    "B/36/HighTwo-108.json",
    "B/36/HighTwo.py",
    "B/36/Inner-150-39.json.gz",
    "B/36/Inner-150-45.json.gz",
    "B/36/Inner-256-80.json.gz",
    "B/36/Inner150.py",
    "B/36/Internal156.json.gz",
    "B/36/Internal156.py",
    "B/36/Joint156.json",
    "B/36/Joint156.py",
    "B/36/LateHeights-102.json",
    "B/36/LateHeights-108.json",
    "B/36/LateHeights.py",
    "B/36/Linear-150-8-K18.json",
    "B/36/Linear-150-8.json",
    "B/36/Linear-256-11-K18.json",
    "B/36/Linear-256-11.json",
    "B/36/Linear-256-6-K18.json",
    "B/36/Linear.py",
    "B/36/LinearFast.py",
    "B/36/LinearProof.md",
    "B/36/Local-150-8-45-Tax.json",
    "B/36/Local-150-8-45.json",
    "B/36/Local-256-11-80-Tax.json",
    "B/36/Local-256-11-80.json",
    "B/36/Local-256-6-80-Tax.json",
    "B/36/LocalBlocks.py",
    "B/36/Orders-150.json",
    "B/36/Orders-256.json",
    "B/36/Outer156.json",
    "B/36/Premium36.py",
    "B/36/Priced256.py",
    "B/36/Proof156.md",
    "B/36/Proof256.md",
    "B/36/ProofHighTwo.md",
    "B/36/R150/Tariff8.json.gz",
    "B/36/Reserve256.py",
    "B/36/Residuals.json",
    "B/36/Results.md",
    "B/36/Role156.json",
    "B/36/Role156.py",
    "B/36/SetDifference.py",
    "B/36/SmallEuler.py",
    "B/36/SmallPrice-102.json",
    "B/36/SmallPrice-108.json",
    "B/36/SplitFraction.py",
    "B/36/TargetPrime.py",
    "B/36/Tariff.py",
    "B/36/Tariff11.json.gz",
    "B/36/Tariff6.json.gz",
    "B/36/Verify.py",
    "B/36/WitnessBounds.py",
    "B/Ecpp-4-4.json",
    "B/Ecpp-4-6.json",
    "B/Grow-4-4.json",
    "B/Grow-4-6.json",
    "G/36/Analyze.py",
    "G/36/Certificate.json",
    "G/36/Full.md",
    "G/36/Verify.py",
    "Literature/Root31Coupled101_51.json",
    "Literature/Root31Coupled25_13.json",
    "Literature/Root31Coupled3_2.json",
    "Literature/Root31Coupled47_24.json",
    "Literature/Root31Coupled61_31.json",
    "Literature/Root31Vector101_51.json",
    "Literature/Root31Vector25_13.json",
    "Literature/Root31Vector47_24.json",
    "PR_BODY.md",
))


def tracked_files() -> list[str]:
    proc = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return sorted(p.decode("utf-8") for p in proc.stdout.split(b"\x00") if p)


def resolve_href(source: str, href: str) -> Path | None:
    href = href.strip()
    if href.startswith("<") and ">" in href:
        href = href[1:href.index(">")]
    else:
        href = href.split(maxsplit=1)[0]
    if not href or href.startswith(("#", "//")):
        return None
    parsed = urlparse(href)
    if parsed.scheme or parsed.netloc:
        return None
    relative = unquote(parsed.path)
    if not relative:
        return None
    return (ROOT / source).parent / relative


# Preserve the PR #28 packet paths used by the archived replays and links.
STUDY_FROZEN_PATHS = frozenset('StudyDec02/' + name for name in (
    ".gitattributes",
    "Decision/Receipt-b7c7cf3d2af3996c.json",
    "Decision/blind.jsonl",
    "Decision/history.jsonl",
    "F24/Axis2_26.json",
    "F24/Axis2_36.json",
    "F24/Focus_any_0.json",
    "F24/Focus_has3_0.json",
    "F24/Focus_no3_0.json",
    "Low/axis1.py",
    "Low/axis22.py",
    "Low/bans.py",
    "Low/finish_axis.py",
    "Low/forest.py",
    "Low/linear.py",
    "Low/scan.py",
    "Low/seal_axis1.py",
    "Low/seal_exterior.py",
    "Low/seal_forest.py",
    "Low/seal_support.py",
))


def main() -> int:
    failures: list[str] = []
    paths = tracked_files()
    unified_evening_legacy = {
        path for path in UNIFIED_EVENING_LEGACY.read_text(encoding="utf-8").splitlines()
        if path and not path.startswith("#")
    }
    conserved = set(CONSERVED_PACKET_NAMES.read_text(encoding='utf-8').splitlines())
    assert all(p.startswith('Research/Conserved2400/') and p.endswith(('.json','.json.gz')) and p in paths for p in conserved)
    # Git stores exact path spelling even on case-insensitive worktrees. Only
    # accept published targets, not untracked files or case-folded aliases.
    published = set(paths) | {"."}
    for rel in paths:
        parent = dirname(rel)
        while parent and parent not in published:
            published.add(parent)
            parent = dirname(parent)
    flash_overnight_legacy = {
        path for path in FLASH_OVERNIGHT_PACKET_NAMES.read_text(encoding="utf-8").splitlines()
        if path and not path.startswith("#")
    }
    assert all(p.startswith("Research/FlashOvernight2400/") and p in published
               for p in flash_overnight_legacy)
    dec04_frontier_legacy = set(DEC04_FRONTIER_LEGACY.read_text(encoding="utf-8").splitlines())
    assert all(p.startswith("Research/Dec04Frontier2400/") and p in paths
               for p in dec04_frontier_legacy)
    # Keep exceptions restricted to the exact tracked packet files; links are still checked.
    dec04_proof_packet = set(DEC04_PROOF_PACKET_PATHS.read_text(encoding="utf-8").splitlines())
    assert all(p.startswith(("Research/P19I00006/", "Research/OpenSourceSolverResearch/")) and p in paths
               for p in dec04_proof_packet)
    for rel in paths:
        if rel in dec04_proof_packet or rel in dec04_frontier_legacy or rel in flash_overnight_legacy or rel in STUDY_FROZEN_PATHS:
            continue
        segments = rel.split("/")
        for idx, segment in enumerate(segments):
            if rel in DUAL_KEY_FROZEN_PATHS:
                continue
            if segment in PLATFORM_PARTS and (
                segment != "workflows" or (idx > 0 and segments[idx - 1] == ".github")
            ):
                continue
            if idx == len(segments) - 1 and rel in unified_evening_legacy:
                continue
            # Mainline PR #36 uses this Git control file to preserve certificate bytes.
            if segment == '.gitattributes' and rel in {
                'Research/P19I00009/A/.gitattributes',
                'Research/CounterexampleGuidedTheoremDiscovery/.gitattributes',
            }:
                continue
            if segment.startswith("."):
                failures.append(f"noncanonical dot path: {rel}")
                break
            if idx == len(segments) - 1:
                base, separator, ext = segment.partition(".")
                if not separator or not EXTENSION.fullmatch(ext):
                    failures.append(f"invalid file suffix: {rel}")
                    break
                if (not FILE_NAME.fullmatch(base) and not ECPP_CERTIFICATE.fullmatch(rel)
                        and rel not in LEGACY_PACKET_PATHS and rel not in conserved):
                    failures.append(f"non-PascalCase file: {rel}")
                    break
            elif not FILE_NAME.fullmatch(segment):
                failures.append(f"non-PascalCase folder: {rel}")
                break
        if rel.startswith("Research/2026-11-22/"):
            failures.append(f"retired research directory: {rel}")

    for rel in paths:
        if not rel.endswith(".md"):
            continue
        try:
            content = (ROOT / rel).read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            failures.append(f"invalid UTF-8 Markdown: {rel}: {error}")
            continue
        refs = [m.group(1) for m in INLINE_LINK.finditer(content)]
        refs += [m.group(1) for m in REFERENCE_LINK.finditer(content)]
        for href in refs:
            target = resolve_href(rel, href)
            if target is None:
                continue
            resolved = target.resolve()
            if not target.is_relative_to(ROOT) or not resolved.is_relative_to(ROOT):
                failures.append(f"link escapes repository: {rel}: {href}")
            elif (normpath(target.relative_to(ROOT).as_posix()) not in published
                  or not target.exists()):
                failures.append(f"missing, untracked or mis-cased local link: {rel}: {href}")

    if failures:
        for item in failures:
            print("FAIL:", item)
        print(f"REPOSITORY_STRUCTURE_FAILED issues={len(failures)} files={len(paths)}")
        return 1
    print(f"REPOSITORY_STRUCTURE_OK files={len(paths)} markdown_links_verified=YES")
    return 0


if __name__ == "__main__":
    sys.exit(main())
