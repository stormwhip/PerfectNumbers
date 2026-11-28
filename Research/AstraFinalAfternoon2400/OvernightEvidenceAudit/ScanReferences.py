"""Part A: exhaustive reference scanner for the PerfectNumbers repository.

Scans every committed Markdown, Python, shell, C++, JSON and plain-text file for
references to *local repository files* and reports the ones whose target does
not exist in the working tree nor in any committed git object.

Reference kinds extracted
  md-link      markdown links ](target) (relative targets only)
  command      interpreter/g++ command lines naming a *.py/*.sh/*.cpp file
  string       quoted file names / paths inside code (*.py, *.json, *.gz, ...)
  glob         Path.glob("pattern") / glob("pattern") literals
  import       top-level Python imports that are neither stdlib nor third party
  external     absolute non-repository paths (/home/..., /mnt/..., ...)

Outputs (in this directory):
  missing_references.json   every missing target with citing file:line and kind
  reference_inventory.json  per-file extracted references (supporting data)

Run:  python -I -S -B -X int_max_str_digits=0 ScanReferences.py
"""
from pathlib import Path
import json
import os
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import frozen_io                                      # noqa: E402
TEXT_EXT = {".md", ".py", ".sh", ".cpp", ".hpp", ".json", ".txt", ".csv",
            ".tsv", ".jsonl", ".yml"}
SKIP_DIRS = {".git", "Build", ".venv", "__pycache__"}
THIRD_PARTY = {"flint", "numpy", "scipy", "sympy", "gmpy2", "sage", "C",
               "setuptools", "pip", "pytest", "joblib", "mpmath", "psutil"}
EXTERNAL_PREFIX = ("/home/", "/mnt/", "/opt/", "/tmp/", "/usr/", "/var/",
                   "/root/", "/Volumes/", "C:\\", "D:\\")


# --------------------------------------------------------------------------- #
def git(*args):
    return subprocess.check_output(["git", *args], cwd=str(REPO), text=True,
                                   encoding="utf-8", errors="replace")


def committed_files():
    # Pin everything to the frozen HEAD commit: concurrent teammate branches and
    # index/staging changes must not alter the audited baseline.
    head = git("rev-parse", "HEAD").strip()
    tracked = set(git("ls-tree", "-r", "--name-only", "HEAD").splitlines())
    objects = set()
    for line in git("rev-list", "--objects", "HEAD").splitlines():
        parts = line.split(" ", 1)
        if len(parts) == 2:
            objects.add(parts[1])
    return tracked, objects, head


def repo_files(tracked, objects):
    return sorted({p for p in (tracked | objects) if p})


def read_text(rel):
    """Read the frozen HEAD version of a committed text file."""
    try:
        data = frozen_io.read_bytes(rel)
    except OSError:
        return None
    if b"\x00" in data[:4096]:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin1")


def normalise(p):
    return p.replace("\\", "/").strip()


def resolve(target, citing, tracked, objects):
    """Return (status, resolved, candidates). status in
    ok / ok-root / ok-basename / missing / external."""
    t = target.strip().strip("<>").strip()
    if not t or t.startswith("#") or t.startswith("http:") or \
       t.startswith("https:") or t.startswith("mailto:") or t.startswith("ftp:"):
        return "external-url", None, []
    t = t.split("#", 1)[0].split("?", 1)[0]
    if not t:
        return "external-url", None, []
    t = t.replace("%20", " ")
    uniq = {normalise(t)}
    if t.startswith("./"):
        uniq.add(normalise(t[2:]))
    cands = []
    base = os.path.dirname(citing)
    for c in uniq:
        if os.path.isabs(c):
            cands.append(normalise(c))
        else:
            cands.append(normalise(os.path.normpath(os.path.join(base, c))))
            cands.append(normalise(os.path.normpath(c)))
    for c in cands:
        if c.startswith("../"):
            continue
        if c in tracked or c in objects or (REPO / c).is_file() or \
           (REPO / c).is_dir():
            return ("ok" if c == cands[0] else "ok-alt"), c, cands
    return "missing", None, cands


def basename_status(target, basenames):
    base = os.path.basename(normalise(target.rstrip("/")))
    if not base:
        return "missing-basename", []
    hits = basenames.get(base, [])
    if hits:
        return "ok-basename", hits
    return "missing", []


# --------------------------------------------------------------------------- #
RE_MD_LINK = re.compile(r"\]\(\s*<?([^)>\s]+)>?(?:\s+\"[^\"]*\")?\s*\)")
RE_COMMAND = re.compile(
    r"(?:python(?:3)?|bash|sh|g\+\+|clang\+\+)\s+"
    r"(?:[-\w./=:,'\"*]+ +)*"
    r"([\w./\\-]+\.(?:json\.gz|json|py|sh|cpp|md))")
RE_STRING = re.compile(
    r"[\"']([A-Za-z0-9_][A-Za-z0-9_./\\-]*\.(?:json\.gz|json|py|md|cpp|sh|txt|csv|bin|dat|idx|gz))[\"']")
RE_GLOB = re.compile(r"\.glob\(\s*[fr]?[\"']([^\"']+)[\"']\s*\)")
RE_EXTERNAL = re.compile(r"[\"'](/(?:home|mnt|opt|tmp|root|usr|var|Volumes)/[^\"'\s]{0,200})[\"']")
RE_IMPORT = re.compile(r"^\s*(?:from\s+([A-Za-z_][\w.]*)\s+import|import\s+([A-Za-z_][\w.,\s]*))")
RE_MENTION = re.compile(
    r"(?<![\w/.\\-])([A-Za-z0-9_][A-Za-z0-9_.\\-]*\.(?:json\.gz|json|py|cpp|sh|md))"
    r"(?![\w/-])")


def extract(path, text):
    refs = []

    def add(kind, raw, line):
        refs.append(dict(kind=kind, raw=raw.strip(), line=line))

    for i, line in enumerate(text.splitlines(), 1):
        if path.endswith(".md"):
            for m in RE_MD_LINK.finditer(line):
                t = m.group(1)
                if re.match(r"(?:https?|mailto|ftp):", t):
                    continue
                if "/" in t or t.startswith(".") or re.search(
                        r"\.(py|md|json|json\.gz|cpp|sh|txt|csv|bin)$", t):
                    add("md-link", t, i)
        for m in RE_COMMAND.finditer(line):
            add("command", m.group(1), i)
        for m in RE_STRING.finditer(line):
            token = m.group(1)
            if "/" in token or "\\" in token or token.endswith(
                    (".py", ".cpp", ".sh", ".json.gz", ".dat", ".idx", ".bin")):
                add("string", token, i)
        for m in RE_GLOB.finditer(line):
            add("glob", m.group(1), i)
        for m in RE_EXTERNAL.finditer(line):
            add("external", m.group(1), i)
        if path.endswith(".md"):
            for m in RE_MENTION.finditer(line):
                add("mention", m.group(1), i)
        if path.endswith(".py"):
            m = RE_IMPORT.match(line)
            if m:
                if m.group(1):
                    root = m.group(1).split(".")[0]
                else:
                    toks = [t for t in re.split(r"[,\s]+", m.group(2))
                            if t and t != "as"]
                    root = toks[0].split(".")[0] if toks else ""
                if root and not root.startswith("."):
                    add("import", root, i)
    return refs


# --------------------------------------------------------------------------- #
def main():
    import time
    t0 = time.time()
    tracked, objects, head = committed_files()
    files = repo_files(tracked, objects)
    all_paths = tracked | objects
    basenames = {}
    for f in files:
        basenames.setdefault(os.path.basename(f), []).append(f)
    text_files = [f for f in files if Path(f).suffix.lower() in TEXT_EXT
                  and not any(part in SKIP_DIRS for part in Path(f).parts)
                  and (REPO / f).is_file()]
    print(f"indexed {len(files)} committed paths, {len(text_files)} text files "
          f"in {time.time() - t0:.1f}s", flush=True)
    inventory = {}
    missing = {}
    cache = {}

    def cached_resolve(raw, citing):
        key = (raw, os.path.dirname(citing))
        if key not in cache:
            cache[key] = resolve(raw, citing, tracked, objects)
        return cache[key]

    def cached_missing_basename(raw):
        key = ("b", raw)
        if key not in cache:
            cache[key] = basename_status(raw, basenames)
        return cache[key]

    nrefs = 0
    for f in text_files:
        text = read_text(f)
        if text is None:
            continue
        refs = extract(f, text)
        nrefs += len(refs)
        kept = []
        seen = set()
        for r in refs:
            kind, raw = r["kind"], r["raw"]
            if (kind, raw) in seen:
                continue
            seen.add((kind, raw))
            if kind == "import":
                root = raw
                if root in sys.stdlib_module_names or root in THIRD_PARTY:
                    continue
                hits = basenames.get(root + ".py", [])
                if not hits:
                    key = "module:" + root
                    missing.setdefault(key, dict(kind="import", raw=root,
                                                 citations=[]))["citations"].append(
                        dict(file=f, line=r["line"]))
                    kept.append(dict(kind="import", raw=root, status="missing"))
                else:
                    kept.append(dict(kind="import", raw=root,
                                     status="ok-basename", resolved=hits[0]))
                continue
            if kind == "external":
                key = "external:" + raw
                missing.setdefault(key, dict(kind="external", raw=raw,
                                             citations=[]))["citations"].append(
                    dict(file=f, line=r["line"]))
                kept.append(dict(kind="external", raw=raw, status="external"))
                continue
            if kind == "glob":
                rx = re.compile("^" + re.escape(raw).replace(r"\*", ".*")
                                .replace(r"\?", ".") + "$")
                hits = [x for x in files if rx.match(os.path.basename(x))]
                if hits:
                    kept.append(dict(kind="glob", raw=raw, status="ok",
                                     matches=len(hits)))
                else:
                    key = "glob:" + raw
                    missing.setdefault(key, dict(kind="glob", raw=raw,
                                                 citations=[]))["citations"].append(
                        dict(file=f, line=r["line"]))
                    kept.append(dict(kind="glob", raw=raw, status="missing"))
                continue
            status, resolved, _c = cached_resolve(raw, f)
            if status in ("ok", "ok-alt"):
                kept.append(dict(kind=kind, raw=raw, status=status,
                                 resolved=resolved))
                continue
            if status == "external-url":
                continue
            bstat, bhits = cached_missing_basename(raw)
            if bstat == "ok-basename":
                kept.append(dict(kind=kind, raw=raw, status="stale-path",
                                 resolved=bhits[0]))
                continue
            key = "path:" + normalise(raw)
            missing.setdefault(key, dict(kind=kind, raw=raw,
                                         citations=[]))["citations"].append(
                dict(file=f, line=r["line"]))
            kept.append(dict(kind=kind, raw=raw, status="missing"))
        if kept:
            inventory[f] = kept
        if len(inventory) % 500 == 0 and len(inventory):
            print(f"  ... {len(inventory)} files, {time.time() - t0:.1f}s",
                  flush=True)
    print(f"extracted {nrefs} raw references in {time.time() - t0:.1f}s, "
          f"resolving", flush=True)
    # aggregate: split path: records by basename where the same basename is cited
    # with different relative prefixes (report once, keep all citations)
    agg = {}
    for key, rec in missing.items():
        if key.startswith("path:"):
            base = os.path.basename(rec["raw"].rstrip("/"))
            k2 = "basename:" + base if base else key
        else:
            k2 = key
        slot = agg.setdefault(k2, dict(kind=rec["kind"], raw=rec["raw"],
                                       citations=[]))
        slot["citations"].extend(rec["citations"])
    for k in agg:
        uniq = {(c["file"], c["line"]) for c in agg[k]["citations"]}
        agg[k]["citations"] = [dict(file=a, line=b) for a, b in sorted(uniq)]
        agg[k]["n_citations"] = len(agg[k]["citations"])
    out = dict(repo=dict(baseline_commit=head, tracked=len(tracked),
                         objects=len(objects),
                         scanned_text_files=len(text_files),
                         files_with_references=len(inventory)),
               missing=agg)
    (HERE / "missing_references.json").write_text(
        json.dumps(out, indent=1, sort_keys=True), encoding="utf-8")
    (HERE / "reference_inventory.json").write_text(
        json.dumps(inventory, indent=0, sort_keys=True), encoding="utf-8")
    print(f"scanned {len(text_files)} committed text files "
          f"({len(inventory)} have local references); "
          f"missing targets: {len(agg)}", flush=True)
    for k in sorted(agg):
        rec = agg[k]
        print(f"  MISSING [{rec['kind']}] {k}  citations={rec['n_citations']} "
              f"first={rec['citations'][0]['file']}:{rec['citations'][0]['line']}",
              flush=True)
    print("SCAN PASS")
    return out


if __name__ == "__main__":
    main()
