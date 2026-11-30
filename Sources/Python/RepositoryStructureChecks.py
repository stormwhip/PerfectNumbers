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
# Exact serialized numerical case identifiers addressed by the frozen proof packets.
# No exemption for directories, Python programs, new unregistered files, or links.
CONSERVED_PACKET_NAMES = ROOT / "Records/ConservedPacketPaths.txt"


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
    for rel in paths:
        segments = rel.split("/")
        for idx, segment in enumerate(segments):
            if segment in PLATFORM_PARTS and (
                segment != "workflows" or (idx > 0 and segments[idx - 1] == ".github")
            ):
                continue
            if idx == len(segments) - 1 and rel in unified_evening_legacy:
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
        content = (ROOT / rel).read_text(encoding="utf-8")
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
