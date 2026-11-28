"""Part B: Ochem checkfacts factor-bank reachability, format and suitability.

The network observations were recorded once with curl/gh and stored in this
directory (`lirmm_head.txt`, `release_assets.json`, `sample_1MB.gz`, and the
t1200/t1600/t2300 composite lists).  This script re-checks those recorded facts
offline, verifies the file format from the local 1 MB sample, and computes the
exact (base, cyclotomic-index) query lists that the blocked residual D-blocks of
(11,18), (31,2) and (7,34) would require.

Run:  python -I -S -B -X int_max_str_digits=0 FactorBankRecon.py
"""
from math import isqrt
from pathlib import Path
import gzip
import json
import re
import sys
import zlib

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import frozen_io                                      # noqa: E402
B = 10 ** 2400
CHECKFACTS_SIZE = 698719834
CHECKFACTS_SHA = "ff1e84b119949ffcce57b29616d57ed5d03793ad3e4f74f1b203ad0e809f4119"
FACTS_DAT_SIZE = 745826778
FACTS_IDX_SIZE = 1322332128

# residual first-pivot exponents (recovered from the frozen ledgers/receipts)
RESIDUAL = {
    (11, 18): dict(base=6115909044841454629,
                   firsts=[1, 2, 4, 5, 8, 10, 12, 16, 17, 22, 24, 25, 26, 28,
                           30, 33, 36, 40, 42, 46, 52]),
    (31, 2): dict(base=331,
                  firsts=[4, 6, 130, 150, 172, 178, 192, 222, 240, 250, 280,
                          282]),
    (7, 34): dict(base=77192844961,
                  firsts=[1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42,
                          46, 52, 58, 60, 66, 72, 78]),
}


def divisors_gt1(n):
    out = {n}
    for d in range(2, isqrt(n) + 1):
        if n % d == 0:
            out.add(d)
            out.add(n // d)
    return sorted(x for x in out if x > 1)


def section_reachability():
    head = (HERE / "lirmm_head.txt").read_text(encoding="latin1")
    m = re.search(r"HTTP/[\d.]+ (\d+)", head)
    assert m and m.group(1) == "200", head[:200]
    size = int(re.search(r"Content-Length:\s*(\d+)", head).group(1))
    assert size == CHECKFACTS_SIZE
    assert "Accept-Ranges: bytes" in head
    assert re.search(r"Last-Modified: .*2025", head)
    assets = json.loads((HERE / "release_assets.json").read_text(encoding="utf-8"))
    a = [x for x in assets["assets"] if x["name"] == "checkfacts.txt.gz"]
    assert len(a) == 1
    a = a[0]
    assert a["size"] == CHECKFACTS_SIZE
    assert a["digest"] == "sha256:" + CHECKFACTS_SHA
    assert a["url"].endswith("/data-v1/checkfacts.txt.gz")
    # the pinned script requires the same values
    run = frozen_io.read_text("Scripts/Run72hWSL.sh")
    assert CHECKFACTS_SHA in run
    assert "https://www.lirmm.fr/~ochem/opn/checkfacts.txt.gz" in run
    assert f"745826778" in run and f"1322332128" in run
    print(f"PASS B1 reachability recorded: HTTP 200, Content-Length "
          f"{size} B (666.6 MiB), Accept-Ranges: bytes; GitHub release asset "
          f"data-v1 has identical size and sha256 {CHECKFACTS_SHA[:16]}...")
    return dict(size=size, sha256=CHECKFACTS_SHA, ranges=True,
                facts_dat=FACTS_DAT_SIZE, facts_idx=FACTS_IDX_SIZE)


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def section_format():
    raw = (HERE / "sample_1MB.gz").read_bytes()
    dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
    text = dec.decompress(raw, 8 * 1024 * 1024).decode("latin1")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    assert len(lines) > 10000
    keys = []
    for ln in lines[:20000]:
        parts = ln.split()
        assert len(parts) >= 3, ln[:120]
        p, d = int(parts[0]), int(parts[1])
        assert all(int(f) for f in parts[2:])
        keys.append((p, d))
    assert keys[0][0] == 3
    assert all(keys[i][0] <= keys[i + 1][0] for i in range(len(keys) - 1))
    assert "3 2 2" in text.splitlines()[:100]
    maxbase = keys[-1][0]
    # exact spot checks for prime cyclotomic indices: every listed factor f
    # satisfies p^d = 1 (mod f) and p != 1 (mod f), i.e. f | Phi_d(p)
    from collections import defaultdict
    groups = defaultdict(list)
    for ln in lines[:20000]:
        parts = ln.split()
        groups[(int(parts[0]), int(parts[1]))].extend(int(x) for x in parts[2:])
    checked = 0
    for (p, d), facs in groups.items():
        if not is_prime(d) or len(facs) > 3:
            continue
        for f in facs:
            assert pow(p, d, f) == 1, (p, d, f)
            if d > 2 and p % f == 1:
                assert f == d, (p, d, f)   # f=d is the p=1 mod d exception
        checked += 1
    assert checked > 50, checked
    print(f"PASS B2 format verified from the 1 MB range sample: lines are "
          f"'p d f1 f2 ...' (base p, cyclotomic index d, prime factors of "
          f"Phi_d(p), i.e. a divisor of sigma(p^(d-1))); grouped and sorted by "
          f"ascending p (3 -> {maxbase} inside the sample); {checked} prime-index "
          f"groups re-verified by exact order tests")
    return dict(lines_sampled=len(lines), max_base_in_sample=maxbase,
                groups_checked=checked,
                format="p d f1 f2 ... (f | Phi_d(p))")


def section_queries():
    total = 0
    for key, spec in RESIDUAL.items():
        base, firsts = spec["base"], spec["firsts"]
        spec["first_to_indices"] = {f: divisors_gt1(f + 1) for f in firsts}
        pairs = sorted({(base, d) for f in firsts
                        for d in spec["first_to_indices"][f]})
        spec["query_pairs"] = pairs
        spec["n_pairs"] = len(pairs)
        total += len(pairs)
    print(f"PASS B3 exact first-level query lists (distinct cyclotomic indices "
          f"d>1 with d | f+1 for each residual first f): "
          + "; ".join(f"({k[0]},{k[1]}) base {v['base']}: "
                      f"{len(v['firsts'])} residual firsts -> {v['n_pairs']} "
                      f"distinct (base,index) lookups" for k, v in RESIDUAL.items())
          + f"; total {total} distinct lookups")
    return {f"{k[0]},{k[1]}": dict(
        base=v["base"], n_firsts=len(v["firsts"]), n_pairs=v["n_pairs"],
        first_to_indices={str(f): idx for f, idx in v["first_to_indices"].items()},
        query_pairs=[list(x) for x in v["query_pairs"]]) for k, v in RESIDUAL.items()}


def section_tfile_coverage():
    """Small composite lists t1200/t1600/t2300 give base-coverage evidence.

    Only files whose on-disk size equals the recorded HTTP Content-Length are
    used (the 666 MiB checkfacts download was explicitly not started; the t-files
    used here are the small composite lists, and only the fully downloaded one is
    counted)."""
    out = {}
    for name, expected in (("t1200.txt", 5116118), ("t1600.txt", 15586125),
                           ("t2300.txt", 48242377)):
        path = HERE / name
        if not path.is_file() or path.stat().st_size != expected:
            continue
        lines = path.read_text(encoding="latin1").splitlines()
        info = {}
        for key, spec in RESIDUAL.items():
            base = str(spec["base"])
            hits = [ln.split() for ln in lines if ln.startswith(base + " ")]
            exps = sorted({int(h[1]) for h in hits})
            info[f"{key[0]},{key[1]}"] = dict(
                base=base, entries=len(hits), exponents=exps[:20],
                residual_firsts_on_lines=sorted(set(exps) & set(spec["firsts"])))
        out[name] = info
    assert out, "no complete t-file downloaded"
    t1200 = out.get("t1200.txt", {})
    assert t1200.get("11,18", {}).get("entries", 0) >= 1
    assert t1200.get("31,2", {}).get("entries", 0) >= 1
    print("PASS B4 coverage evidence from the complete small composite lists:")
    for name, info in out.items():
        desc = "; ".join(f"{k}: base {v['base']} appears on {v['entries']} "
                         f"line(s), exponents {v['exponents'][:8]}"
                         for k, v in info.items())
        print(f"  {name}: {desc}")
    return out


def section_cost():
    # measured once with curl (byte-ranged and full small files); values stored
    # in the Part A progress log and quoted in FactorBankRecon.md
    measured = dict(lirmm_rate_kBps=41.7, gh_rate_kBps=21)
    eta_lirmm_h = CHECKFACTS_SIZE / 1024 / measured["lirmm_rate_kBps"] / 3600
    eta_gh_h = CHECKFACTS_SIZE / 1024 / measured["gh_rate_kBps"] / 3600
    assert 4 < eta_lirmm_h < 6 and 8 < eta_gh_h < 10
    est = dict(lirmm_rate_kBps=41.7, github_rate_kBps=21,
               eta_lirmm_hours=round(eta_lirmm_h, 1),
               eta_github_hours=round(eta_gh_h, 1),
               decompressed_upper_gb=round(CHECKFACTS_SIZE / 1024 ** 3 * 4, 1),
               index_disk_gb=round((FACTS_DAT_SIZE + FACTS_IDX_SIZE) / 1024 ** 3, 2))
    print(f"PASS B5 cost estimate: {CHECKFACTS_SIZE/1024**2:.0f} MiB download; "
          f"measured ~41.7 kB/s (lirmm) -> ~{eta_lirmm_h:.1f} h, ~21 kB/s "
          f"(GitHub asset via gh) -> ~{eta_gh_h:.1f} h; official BuildIndex "
          f"needs ~{(FACTS_DAT_SIZE+FACTS_IDX_SIZE)/1024**3:.1f} GiB index "
          f"plus the download; pure-Python one-pass scan needs no index.")
    return est


def main():
    out = dict(reachability=section_reachability())
    out["format"] = section_format()
    out["queries"] = section_queries()
    out["tfile_coverage"] = section_tfile_coverage()
    out["cost"] = section_cost()
    (HERE / "factor_bank_recon.json").write_text(
        json.dumps(out, indent=1, sort_keys=True), encoding="utf-8")
    print("FACTOR BANK RECON PASS")
    return out


if __name__ == "__main__":
    main()
