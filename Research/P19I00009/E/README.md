# E: resumable V22 search for P19_I00009

No new cell exclusion or global-bound change. This adapter explicitly binds one seed to one checkpoint directory. It reuses the checked open-state reconstruction, bounded child tasks, resource checks and atomic tree grafting in [stock Run.py](../../ProofTreeV22/Run.py) rather than touching C++ or the verifier.

## Windows/WSL commands

From a PowerShell prompt in a repository worktree:

```powershell
$old = '/mnt/e/PerfectNumbers/.agents/worktrees/research-dec04-2400'
$engine = "$old/.v22-local/ProofTreeV22"
$cache = "$old/Research/Dec04Frontier2400/Root1930/Work"
$driver = 'Research/P19I00009/E/Resume.py'
$cell = 'F12_4' # example only; use a separate workspace for each exact seed
$out = ".v22-local/p19-$cell-$PID"

# Import the already searched tree; no C++ search or copy-back to the shared cache.
wsl -d Ubuntu -- python3 -I -S -B $driver --seed "$cache/$cell.seed" --workspace $out --import-tree "$cache/$cell.v22"

# Tiny sample: examine one verified open leaf, not the old whole-cell run.
wsl -d Ubuntu -- python3 -I -S -B $driver --seed "$cache/$cell.seed" --workspace $out --engine $engine --hints "$cache/$cell.hints" --candidates "$cache/$cell.allow" --nodes 8 --seconds 1 --depth 4 --resume-leaves 1

wsl -d Ubuntu -- python3 -I -S -B $driver --seed "$cache/$cell.seed" --workspace $out --verify-only
wsl -d Ubuntu -- python3 -I -S -B Research/P19I00009/E/TestResume.py --engine $engine
```

If no cache exists, build an isolated executable: `wsl -d Ubuntu -- g++ -std=c++20 -O2 Sources/Cpp/ProofTreeV22.cpp -lgmp -o /tmp/p19-e-v22`, then pass `/tmp/p19-e-v22` as the engine. For a *new* tree omit `--import-tree` and `--resume-leaves` on the first search. For verification or import no engine is needed. Use WSL paths (`/mnt/e/...`) for absolute arguments. Native MinGW exposed `libgmp-10.dll` but no GMP development header/link libraries in its install; WSL has `libgmp-dev 6.3.0`, GNU `time` and `timeout`. Native Python has `gmpy2 2.3.2` with site packages enabled; replay itself needs only stdlib.

The local historical executable ran with SHA-256 `a5dee628f8a068f2f177f32c473b59755cc4e061ec2e9259e4a0bca2b0b4684d`. `git diff 52f4c867 research-dec04-2400 -- Sources/Cpp Research/ProofTreeV22` showed identical tracked source there; that is not a reproducibility attestation for the historical binary. The independent checker, not the engine's exit code, determines the tree status. For direct V22 invocation, exit `3` means OPEN and `0` means CLOSED_UNVERIFIED.

## Reuse prior Root1930 work

The historical `$cache` holds per-cell `F2_6`, `F12_…` and `F18_…` seed, hint, candidate, tree and result-log sets. The newer local `E:\PerfectNumbers\.agents\worktrees\paired-frontier-replay\.v22-local\pairedlead` holds `scout.sh`, richer F12_102/F12_112/F18_100/F18_88 runs, `H6Full2.json`/`H6Many-22.json`/`H6Many-others.json`, `Priced12.json`/`Priced18.json`, `Reserved12.json`/`Reserved18.json`, and discovery `db`/`rows`/`ecpps` directories (115/549/216 files at inspection). Prefer the [published frontier](../../Dec04Frontier2400/PairedSnapshot.md) when deciding what is still open. A historical OPEN tree by itself need not reflect subsequent closures or prove that its subcells remain open. Before scheduling factorization, inspect old `ecm-12-*`/`ecm-18-*` logs; B1 values 11000, 50000, 250000 and 1000000 were attempted on the blockers defined in the old `pairedlead/factor.py`.

The extracted offline tools run without installation:

```powershell
$low = "$old/Research/Dec04Frontier2400/LowKeys/Work"
wsl -d Ubuntu -- "$low/pari/usr/bin/gp" --version
wsl -d Ubuntu -- env "LD_LIBRARY_PATH=$low/ecm/usr/lib/x86_64-linux-gnu" "$low/ecm/usr/bin/ecm" -printconfig
```

Use [FactorIndex.py](../../ProofTreeV22/FactorIndex.py) to merge flat caches and export deterministically checked odd uint64 hints (`--source … --repo-cache --emit-hints all`). The C++ engine rechecks actual divisibility; factor hints alone never establish a deduction. Large labels must independently replay offline ECPP. By default the driver loads the [root registry](../../Dec04Frontier2400/Root1930/Registry.json); add other V22ECPP1 registries with repeated `--registry`. `.allow` narrows discovery, not acceptance; unproven entries are discarded, and proven labels inherited from the seed/tree are preserved. For native trees stored in JSON packets, extract the `tree` field and independently supply the corresponding `ecpp` chains in a V22ECPP1 registry. Do not feed mixed custom proof packets to this driver.

## Checkpoint semantics and evidence

- The stock verifier replays imported trees and every candidate graft from the exact state, including inherited `present` and `ban` rows. The driver locks the workspace to prevent concurrent writes to the same checkpoint. A changed seed is rejected. Use one private workspace per agent/seed.
- `Tree.txt` is the latest replayed tree, `Tree-<old digest prefix>.txt` is retained after each accepted graft. `ResumeReceipt.json` lists skipped patches, per-child costs, hashes and status. Cached child search is reused for the same parent digest, leaf position and search configuration; under an unchanged parent/profile, a no-op does **not** advance past the first selected leaves. Increase the leaf limit or change the profile/order only deliberately. `--resume-seconds` is a soft batch cap; in-flight search and independent replay can exceed it. Use `--resume-order headroom` for least remaining size headroom first.
- The F12.h4 sample imported and cold-replayed **5,796 closed / 506 open**, normalized SHA-256 `915a04c0841d27812a78903a1c21dc1db837973cb11d4a27d2cb19c1ee4d0f87`; one leaf × eight C++ nodes left it unchanged. This is not a new result. The synthetic end-to-end test rejects an invalid terminal and changed scope, normalizes CRLF, grafts one independently verified `size` terminal, checks the old-tree backup and cold-replays the final tree.
