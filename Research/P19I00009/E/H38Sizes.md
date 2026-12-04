# h38: 51 additional checked stock leaves from descendant factor caches

The scoped root is `(19^30, T^12, 130027^38)` within `N ≤ 10^2400`, with bans `5,11,17,23,29` independently reconstructed by [B's abundance guard](../B/Abundance.py). The parent remains B's unchanged [H38Resume](../B/Packets/H38Resume.v22.gz), normalized SHA-256 `37530fba7c1fc34fa294d5e5f115eb22e7092fe6726792bfe2eff3123a379612`. B authorized all branches of this checkpoint and did not rerun h38. No A/C branches were used.

| Stage | Closed | Open |
|---|---:|---:|
| B's checked resumed parent | 26,915 | 590 |
| After 51 size grafts | 26,966 | 539 |

**The h38 second cell, f12 fiber, and shard still remain open.** No complete cell/tuple or global lower-bound claim follows.

## Discovery and bounded comparison

[CacheSize.py](CacheSize.py) reconstructs open states from the stock verifier. It reads explicit local row-cache directories (paired worktree `pairedlead/db` and `pairedlead/rows`), takes the union of numeric labels, tests uint64 primality or replays a matching offline ECPP chain, and uses gcd with products of the old and new labels before computing exact size bounds. A candidate is counted only if the old selected bound does **not** exceed `10^2400` and the augmented one does. The new factors can come from any previously indexed row, but their exact divisibility against this state's `D` and primality are required. The method handles Euler discounts via the stock size predicate and makes no claim based on probable-prime labels.

With trial cutoff 75,000, B's historical `.hints` and base-root ECPP subjects, the cache made 964 fresh proved labels available out of 1,574 distinct numeric labels. Of 590 open states, 275 matched at least one fresh label, 167 of those already passed the control bound (not included), and **51** strictly crossed the bound with fresh cache labels. The selected sets use five extra ECPP chains. Raw decimal size headroom of the 51 leaves was 25–220 digits. At the highest-headroom leaf (zero-based tree row 37985, literal line 37986, depth 93), the exact size floor went from 2,204 to 2,465. The one-node GMP comparison (`--nodes 1 --depth 0 --seconds 1 --trial 75000`) returned OPEN with old hints/allow (0 hint hits) versus CLOSED_UNVERIFIED with all ten matched labels (10 hits). No root production search was repeated.

## Cold replay

```text
python -I -S -B Research/P19I00009/E/H38Sizes.py
```

The [size packet](H38Sizes.json) contains only row offsets, depths, prime lists, the parent hash, and five independently checked ECPP chains. Its normalized SHA-256 is `13015d7742a726c4923bb59f9c08b470e86295d6ccb940f7ce69f3f7a48ab4d0`. The full cold-replayed graft has SHA-256 `ab7ef1c06fdcb4b88df347445cc50193843ae6fff0df50662fe46616cf674649`. The [checker](H38Sizes.py) derives the state at each indicated OPEN leaf, verifies each one-line `size` result separately, grafts precisely those 51 statements, then cold-replays the whole updated tree. No historical cache, C++ executable, or network is required. In the isolated E worktree, use `--b-dir ../p19-b-f12/Research/P19I00009/B` to resolve B's committed source and parent. Use `--output .v22-local/H38Grafted.v22` only if a full materialized tree is needed.
