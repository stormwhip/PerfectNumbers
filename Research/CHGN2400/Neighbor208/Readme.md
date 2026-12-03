# Complete `(19,46), q^10, f16.h208` cell exclusion

**Proved exact cell only.** No odd perfect `N≤10^2400` can simultaneously have the four exact prime-power components `19^46`, `23^208`, `4098026841288271^16`, and `Q46^10`, with `Q46=(19^47−1)/18`. No bans, ordinary/Euler-location assumptions, or neighboring height conclusions are added. This does not close its parent or the canonical key.

## How the earlier gap was closed

The [V22 blocker](../../ProofTreeV22/Shared/Blockers.md#L6) described a previously bounded discovery using 731 original and 161 supplemental lattice bands, with 61 uncovered bands. That count was not a frozen list of intervals. We rerun the exact `h208` arithmetic and reconstruct the coverage by intersecting **all** usable authenticated `h210` supplemental ranges with the new windows, including direct ranges. We subtract their union in actual progression-index space. This reuses the same 731 original lattice intervals, all 174 supplemental lattice intervals (13 more than the previous bounded census), and eight inherited direct intervals. It produces **18** connected residual progression gaps, all in the 1,899-bit block `Z=Φ11(Q46)/94254617349630233`. The 61 and 18 use different coverage and partition rules; this is not a claim that exactly 43 old bands were independently certified. The [extracted gap list](Gaps.json) gives exact coordinates `(Z,s,r,a,b)`, for divisors `r+s·x` with `a≤x≤b`; its contents are not assumed by the cold checker.

The old archive SHA-256 pins are enforced by the untouched [h212 reader](../../ProofTreeV22/Lattice212.py#L31-L50) (`7e042c1b4daf490fc846d9ba6cb434fd177df5201dc03ee935f84ff808c4f4b8`) and the [h210 reader](../../ProofTreeV22/Lattice210.py#L39-L50) (`2c4faceacbcd1a14c5a4c28869482f6122870c89ae6ac9db74c4e6cfd92ce2af`). For an old band to count as covered, its arithmetic proof is checked at its original endpoints. Every coverage gap that is at most 450 indices is enumerated. An inherited direct interval is directly checked on its exact intersection, not promoted to a lattice proof. The sole new archive consists of **18 witnesses**, one centered CHGN polynomial window per actual gap. Shortness and integer lattice membership are checked with the [parent cold engine](../Verify.py); every exact integer root is tested for divisibility and any hits are returned to the Euler screen. No unverified discovery result or divisibility-by-an-expected-cofactor assumption enters coverage.

## Full arithmetic scope

The [replay](Replay.py) authenticates `Q46` via the offline [V22 primality registry](../../ProofTreeV22/BigPrime.py), reconstructs the exact seed and entire compulsory factor partition, and derives the target-23 deficiency `g=207`. It replays the V22 weight-`9/9` [reserve and nonlinear calculation](../../ProofTreeV22/LTEReserve.py) rather than assuming that `h210` or `h212` rules out `h208`. It checks 1,120 nonlinear root entries and finds no remaining nonlinear Euler candidate. For linear Euler, it reconstructs every possible exact `v23(q+1)` with a nonzero budget, proves the exterior progression empty, and checks all internal candidates in the named/split blocks via ordinary completion and output-return bounds. Prime-order refinement is used only where the block divides a certified prime-index cyclotomic and does not contain its exceptional prime. The completed linear census has **78 lattice calls and 389,123 direct probes** (including intersections of old direct ranges). Candidates that survive the lattice/direct stage are checked against the exact valuation, multiplicity, return cost, and explicit Fermat compositeness filters; a surviving eligible base fails the proof. Only then is the exact seed reported impossible.

## Discovery workload and replay

The new windows have 16–320-bit progression lengths. All fitted at dimensions **4–10** with the centered signed basis (historical archive cap 12), maximum scaled matrix-entry magnitude 9,107 bits, and optional FLINT reductions under 0.4 seconds per gap during the successful run. A dense `10×10` matrix with all entry payloads at that upper bit length would use at most about 114 kB of raw integer payload (not a bound on Python, FLINT, or process memory). Splitting or larger dimensions was not needed. The final standard-library complete cell replay took about **4.7 seconds** on the current Windows workstation.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| [Certificate](Certificate.json.gz) | 38,877 | `b408f9e653243a7977d8cf80af3c9e70162913ce8c5bcaab147bc65b2523bcbd` |
| [Canonical gap list](Gaps.json) (LF) | 18,964 | `45df2fe6f9610b7a767ea5778c374b0b6d2b913f02a7ddb1bd792768da131ac9` |

```text
python -I -S -B Research/CHGN2400/Neighbor208/Replay.py
python -I -S -B Research/CHGN2400/Neighbor208/Test.py
```

Optional [discovery](Discover.py) imports FLINT and processes only the gap list. To rebuild that exact list independently and regenerate to a separate archive:

```text
python -I -S -B Research/CHGN2400/Neighbor208/Replay.py --gaps Research/CHGN2400/Neighbor208/Gaps.json
python -B Research/CHGN2400/Neighbor208/Discover.py --max-h 12 --output Research/CHGN2400/Neighbor208/Regenerated.json.gz
python -I -S -B Research/CHGN2400/Neighbor208/Replay.py Research/CHGN2400/Neighbor208/Regenerated.json.gz
```

`--gaps` is a coverage diagnostic and is never a proof of the cell. An explicitly supplied witness archive may differ in bytes but must cover exactly the reconstructed 18 intervals and must pass every arithmetic check.
