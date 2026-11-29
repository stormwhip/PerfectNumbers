"""Frozen-input reader: always read the HEAD commit's version of a committed
file, never the (possibly concurrently modified) working-tree copy.

The shared workspace is used by several agents at once; a teammate edited
`Research/AstraFinalAfternoon2400/Results.json` in the working tree while this
audit ran.  Pinning every frozen input to the baseline commit keeps the audit
reproducible.
"""
from functools import cache
from hashlib import sha256
from pathlib import Path
import json
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=str(REPO))


@cache
def head_commit():
    return git("rev-parse", "HEAD").decode().strip()


@cache
def modified():
    """Tracked paths whose working-tree copy differs from HEAD (concurrency)."""
    out = git("diff", "--name-only", "HEAD").decode().splitlines()
    return set(out)


@cache
def read_bytes(rel):
    # The working tree is identical to HEAD except for files currently edited by
    # a concurrent teammate; only those need a `git show`.
    if rel not in modified():
        p = REPO / rel
        if p.is_file():
            return p.read_bytes()
    try:
        return git("show", f"HEAD:{rel}")
    except subprocess.CalledProcessError:
        return (REPO / rel).read_bytes()


def read_text(rel):
    return read_bytes(rel).decode("utf-8", errors="replace")


def read_json(rel):
    return json.loads(read_text(rel))


def digest(rel):
    return sha256(read_bytes(rel)).hexdigest()
