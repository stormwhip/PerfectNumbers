# Exact `f16.h204` and `f16.h198` neighboring cells in `(19,46)`

For either `h` separately, the exact seed has `19^46`, `Q46^10`, `4098026841288271^16`, and `23^h`, with `Q46=(19^47−1)/18`. The target is all odd perfect `N≤10^2400` at those exact components, without any extra bans or Euler-location hypothesis. `h204` and `h198` have independent certificates; neither assumes the closure of the other. A diagnostic extraction or incomplete gap fill is not a proof.

The earlier `h210` is **already closed**, explicitly in the [V22 proof](../../ProofTreeV22/Proof.md#L123-L125) and [result ledger](../../ProofTreeV22/Results.json). So are `h212` and several higher heights. We reuse authenticated interval certificates from [V22](../../ProofTreeV22/Lattice210.py) and [h208](../Neighbor208/Readme.md), not the fact that the neighboring cells themselves were closed. At the exact new seed, the [replay](Replay.py) starts from the full prime-certified factor partition and reconstructs the reserve arithmetic. Only when a current divisor progression and inherited witness share block, modulus, residue, and a genuine overlapping index interval is it credited. Inherited witnesses are cold-checked at their original endpoints. Any divisor hit is clipped to the true overlap and still must be screened as a potential Euler base. Every other candidate lies in a direct range or one of the exact freshly regenerated gaps. Their entire ordered list is digest-pinned and separately derived from the input proof, not trusted as a coverage axiom.

| Exact height | Nonlinear root entries | Linear wide calls | h212 lattice | h210 lattice / direct | h208 lattice | Fresh gaps | Direct probes | Bit lengths of gap widths |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 204 | 1,131 | 79 | 723 | 174 / 8 | 18 | 24 | 389,123 | 16–343 |
| 198 | 1,142 | 80 | 706 | 174 / 7 | 18 | 37 | 389,122 | 36–370 |

All fresh gaps are in the same 1,899-bit residual `Φ11(Q46)/94254617349630233`; no other block is left to heuristic oracles. No nonlinear exterior candidate or linear exterior progression remains in either replay. The budget, exact target shifts, factor partition by height, and prime-order restrictions are recalculated; a genuine survivor fails the proof. New centered polynomial witnesses use the [same exact root and lattice checker](../Verify.py), with thin direct windows where applicable.

## Frozen inventory and workload ranking

The [Dec02 exact coverage receipt](../../Dec02Frontier2400/NineteenDomains/Q10RowCoverage.json) has 102 remaining `f16` heights. The verified V22 result ledger removes exactly seven (`210,212,218,222,226,228,232`). The separate `h208` certificate removes one more. Adding these two new exclusions leaves **92 heights in this named union**, checked by [Inventory.py](Inventory.py), not by an exhaustive literature search. It is not a proof of any other height or closure of the `f16` second-coordinate row.

A read-only prospective preflight reusing h208/h204 (not h198) gives 34 gaps up to 383 width bits at `h196` and 43 up to 401 bits at `h192`, all in the same unnamed residual. These are the first two ranked further attempts, not proofs. `h190` additionally hits a nonempty exterior Euler window; `h186` changes order eligibility before linear discovery; `h184/h182` hit nonlinear internal window limits. The increasingly wide h196/h192 gaps suggest improving the analytic interval bound before launching a much larger tiling. Do not blindly extrapolate proof success to those lower heights.

## Standard-library replay

```text
python -I -S -B Research/CHGN2400/Neighbor204/Replay.py 204
python -I -S -B Research/CHGN2400/Neighbor204/Replay.py 198
python -I -S -B Research/CHGN2400/Neighbor204/Test.py
python -I -S -B Research/CHGN2400/Neighbor204/Inventory.py
```

The independent guides [Gaps204](Gaps204.json) (SHA-256 `f01d204d4533a8b4e105fc95e2853f6bbc33a93f4192a289986578d0fd3aca81`) and [Gaps198](Gaps198.json) (SHA-256 `6e82fb6f8147c43f86c9c36f2e9456c4bb51bcb2b0d80961ec94556830e47127`) are canonical LF JSON. The [h204 archive](H204.json.gz) is 683,739 bytes (SHA-256 `123ee5bb9312c60b7bc6a8c2728e55c2459cf67dd8ca422a1a5979922e94e6e7`), 555 centered windows, max dimension 14 and scaled matrix-entry bit length ≤11,931 in the successful discovery run. The final h204 cold replay was about 4.6 seconds on this workstation. The [h198 archive](H198.json.gz) is 362,450 bytes (SHA-256 `1940675af00918969bedaa915d0dce31e38ae0ca30f62590b611597a35914ffc`), 95 centered windows, max dimension 16 and largest attempted scaled entry 16,168 bits; cold replay took about 3.6 seconds. For discovery, h198 splits by the midpoint of divisor bit lengths when they differ by at least six. This keeps the lower divisor bound used by the centered-lattice determinant test closer to its typical divisor in each window. Compared with equal index bisection, it reduces several gaps from over a hundred tiles apiece to 3–6, while leaving the proof verifier and exact gap coordinates unchanged.

Optional [discovery](Discover.py) uses FLINT only to propose short polynomials. For each selected height, run `Replay.py HEIGHT --gaps OUTPUT` to extract the canonical list, then `Discover.py HEIGHT --max-h 16 --output ARCHIVE` with that extracted list available in this directory. Replay a regenerated archive with `Replay.py HEIGHT ARCHIVE`. `--gaps` records diagnostics only and never reports a complete proof.
