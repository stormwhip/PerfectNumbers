"""Generate README_bank.md from the dump, validation summary and factor table.

Run (WSL or Windows): python3 gen_readme.py
"""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
dump = json.loads((HERE / "factor_dump.json").read_text())
val = json.loads((HERE / "validation_summary.json").read_text())
table = (HERE / "factor_table.md").read_text()
anchors = dump.get("anchors", {})
T = "6115909044841454629"
T16 = "50544702849929377"

# collect the large labels lacking an in-repo ECPP chain
missing_ecpp = []
for key in ("11,18", "11,16", "31,2", "7,34"):
    for fib in dump["keys"][key]["fibers"]:
        for f in fib["D"].get("factors", []):
            if f["status"] == "large-bank-claimed" and not f["in_repo_ecpp"]:
                missing_ecpp.append((key, fib["F"], f["f"], f["bits"]))

fully = val["d_fully_factored"]
L = []
A = L.append
A("# Local checkfacts factor-bank tool + factor dump (task-16)\n")
A("Discovery-only artefact. The factorizations below come from the local "
  "Ochem/data-v1 checkfacts bank; they are **not** acceptance evidence on "
  "their own. Large labels still need in-repo Pocklington / ECPP / Pratt "
  "chains before any proof may use them, and every claim here was checked by "
  "exact integer division (`validate_dump.py`, no bank access needed).\n")

A("## 1. Bank identity and location\n")
A("- WSL Ubuntu, read-only bank directory `/home/storm/opn/` (owner `storm`).")
A("- `facts.idx` = **1,322,332,128 B** = 32 bytes x **41,322,879** sorted "
  "`IdxEntry` records; `facts.dat` = **745,826,778 B** of factor text. Both "
  "sizes match `Scripts/Run72hWSL.sh` exactly.")
A("- Built by `/home/storm/opn/build_index.cpp` from `checkfacts.txt.gz` with "
  "sha256 `ff1e84b119949ffcce57b29616d57ed5d03793ad3e4f74f1b203ad0e809f4119` "
  "(the pinned input; `build_index` and `opn_tree_v5.cpp` are present "
  "alongside). The local `facts.*` were not rebuilt here; only the query tool "
  "and dumps were produced.\n")

A("## 2. Exact query protocol\n")
A("`facts.idx` is a sorted array of `struct IdxEntry {uint64 h1, h2, offset; "
  "uint32 len;}` (28 bytes payload, **32-byte stride**, little endian). The "
  "key string is `\"<base> <d>\"` (decimal, single space). Its 128-bit key is "
  "the FNV-1a / SplitMix mix used in `build_index.cpp` and "
  "`opn_tree_v5.cpp::hash128`:\n")
A("```text")
A("a = 14695981039346656037; b = 1099511628211 ^ 0x9e3779b97f4a7c15")
A("for byte c in key:  a = (a^c)*1099511628211 mod 2^64")
A("                    b = ((b^c)*0xbf58476d1ce4e5b9 mod 2^64) ^ (b>>31)")
A("```")
A("Binary search on `(h1,h2)` (h1 first), then read `facts.dat[offset:offset+"
  "len]` and split into decimal integers. Repeated integers encode "
  "multiplicity. `bank_query.py` implements exactly this with `mmap` "
  "(stdlib only).\n")
A("### What the key means (validated, and a correction to task-12)")
A("`opn_tree_v5.cpp::get_sigma_fact(p,a)` uses key `p+\" \"+str(a+1)` and "
  "treats the returned integers as factors of `sigma(p^a)`. Empirically the "
  "bank stores entries only for **prime** `D = a+1`: all 28,857 keys in a "
  "1 MB sample of the raw stream have prime `D`, and every query with a "
  "composite `D` (3 4, 3 6, 3 12, 3 9, 331 132, ...) returns empty. For prime "
  "`D`, `sigma(p^{D-1}) = Phi_D(p)`, so a bank value is a prime factor of the "
  "cyclotomic block `Phi_D(p)`. Composite-index blocks are **not** in the "
  "bank; the dump factors them by exact computation plus trial division "
  "<= 100000.\n")
A("Protocol anchors (checked by `validate_dump.py`):\n")
A(f"- key `11 19` returns exactly `[{T}]` = `sigma(11^18)`;")
A(f"- the committed (11,18) f=9 forest split prime "
  f"`641963186899372033350364829221389409361` is returned under key "
  f"`{T} 5` and divides `Phi_5({T})` exactly;")
A(f"- the committed (11,16) f=25 divisor `239337374873` is returned under key "
  f"`{T16} 2` and divides `Phi_2({T16})` exactly;")
A("- `3 3 -> [13]`, `3 13 -> [797161]` match exact cyclotomic values.\n")

A("## 3. Files and commands\n")
A("| file | role |")
A("|---|---|")
A("| `bank_query.py` | stdlib mmap query tool + `--selfcheck` |")
A("| `bank_dump.py` | queries the bank and writes `factor_dump.json`, "
  "`raw_query_results.json` |")
A("| `factor_dump.json` | per-fiber cyclotomic blocks, compulsory residue `D`, "
  "validated factor lists, primality labels, protocol anchors |")
A("| `raw_query_results.json` | raw integer lists returned for every queried "
  "key |")
A("| `validate_dump.py` | exact-integer revalidation without the bank |")
A("| `validation_summary.json` | validator output digest/counts |")
A("| `factor_table.md` | per-fiber summary table |")
A("| `gen_readme.py` | regenerates this README |")
A("")
A("```sh")
A("# inside WSL Ubuntu")
A("cd /mnt/e/PerfectNumbers/Research/AstraFinalAfternoon2400/"
  "OvernightEvidenceAudit/bank")
A("python3 bank_query.py --selfcheck")
A("python3 bank_dump.py              # queries /home/storm/opn/facts.*")
A("# on Windows or WSL (no bank needed):")
A("python -I -S -B -X int_max_str_digits=0 validate_dump.py")
A("```\n")

A("## 4. Validation result\n")
A(f"- {val['fibers']} residual fibers, {val['blocks']} cyclotomic blocks, "
  f"{val['factors']} dumped factors re-divided exactly into `Phi_d(base)` "
  f"with exact multiplicities; {val['first_level_factor_checks']} first-level "
  f"factor checks.")
A(f"- `sigma(base^F)` and `D = sigma(X)/gcd(sigma(X),X)` recomputed exactly for "
  f"every fiber; the dumped factor product divides `D`, and "
  f"`D fully factored` is claimed only when the product equals `D` exactly.")
A(f"- **{len(fully)} of 72 residual fibers now have a completely factored "
  f"compulsory residue D**: `{', '.join(fully)}`.")
A(f"- {val['d_partial']} fibers remain partially factored (unfactored cofactor "
  f"digits in the table).")
A("- (7,34)'s base `77192844961` is **absent from the entire bank** (zero "
  "factors under every key `77192844961 *`); its small-F factors above come "
  "only from exact `Phi` computation, trial division and the committed "
  "`sigma(7^34)` factorization.\n")

A("## 5. Blocked-key findings (what this unblocks)\n")
A("- **(11,18)**: all 21 residual firsts have bank factors; **D fully factored "
  "for F = 1, 2, 4, 10, 22, 28** -> these six first fibers are search-ready "
  "for forest certificates. F=16 still has only one known 40-digit factor of "
  "`Phi_17(t)` (220-digit cofactor) in this local snapshot.")
A("- **(11,16)**: all 18 residual firsts have bank factors; **D fully factored "
  "for F = 1, 2, 4, 6, 12**. (Committed `Nested.md`/`FinalReceipt.md` give 18 "
  "residual firsts; the task brief said 16.)")
A("- **(31,2)**: 11/12 residual firsts have bank factors; **D fully factored "
  "for F = 4, 6**; the ten large-exponent residuals (130..282) keep 317-702-"
  "digit unfactored cofactors; F=192 has no bank factors at all (single "
  "484-digit cofactor).")
A("- **(7,34)**: the bank cannot unblock this key: base `77192844961` is "
  "absent. Only F=1 becomes fully factored (via committed A factors); the "
  "other 20 residuals keep 50-850-digit unfactored cofactors. A different "
  "factor source is required for root7-thirtyfour.\n")
A("### Primality / acceptance caveat\n")
A(f"- {val['fibers']} fibers contain "
  f"{sum(len(fib['D'].get('factors', [])) for key in ('11,18','11,16','31,2','7,34') for fib in dump['keys'][key]['fibers'])} "
  "known D factors: all factors below 2^64 were proven prime by deterministic "
  "Miller-Rabin inside the validator; larger labels are marked "
  "`large-bank-claimed`.")
A(f"- {len(missing_ecpp)} large labels lack an in-repo ECPP chain file under "
  f"`Research/NightOrder/ECPP` and therefore need Pocklington/ECPP/Pratt "
  f"certificates before any acceptance:")
for key, F, f, bits in missing_ecpp:
    A(f"  - {key} F={F} ({bits} bits): `{f}`")
A("- The remaining large labels do have an in-repo ECPP chain file keyed by "
  "`sha256(decimal)[:24].json.gz`; primality acceptance still goes through "
  "that committed chain, not through this dump.")
A("- The bank snapshot is dated ~2022/2023 (checkfacts.txt.gz 12/2022); newer "
  "public factorizations may not be present. Composite cyclotomic indices are "
  "never stored in the bank, so composite-index blocks are only trial-factored "
  "<= 100000 here.\n")

A("## 6. Per-fiber table\n")
A(table)
A("\n## 7. Digests\n")
A("```text")
for name in ("factor_dump.json", "raw_query_results.json",
             "validation_summary.json", "factor_table.md",
             "bank_query.py", "bank_dump.py", "validate_dump.py"):
    import hashlib
    A(f"{hashlib.sha256((HERE / name).read_bytes()).hexdigest()}  {name}")
A("```")
(HERE / "README_bank.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("WROTE README_bank.md", len("\n".join(L).splitlines()), "lines")
