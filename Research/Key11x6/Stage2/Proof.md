# (11,6), second batch: independently checked secondary split cells

Freeze `b432094fc9f9811f2a35c4e36bad1884f19ba519`, followed by the six verified first-batch fibers. The initial second-batch state is 63/98 complete first fibers, with 35 open. Every numerical finding below is scoped to exact exponent rows; no whole-key claim follows from removing individual split cells.

## Complete first fiber `f=52`

The [complete certificate](F52Complete.json) closes the 52 fiber with no added primality-support hypothesis. Its compulsory 170-digit root has exact exponent domain `{1,2,4,6}`: exponent 1 forces both 3 and 5; exponent 2 has a certified 307-digit successor and floor 3697; exponent 6 is handled by the exact auxiliary price; exponent 4 forces a 73-digit root with the **unique** admissible exponent 4. On that final exact state a forest gives floor 2638, without factoring the large remaining composite quotients. [Independent stdlib replay](F52CompleteReplay.json) took 846.297 s. Counting this result against the first batch gives **64/98** closed, **34** open, and zero whole keys or shards closed.

## Verified second-generation split domains

[Exact replay](Stage2Replay.json): **26 of 57 legal finite candidates** excluded across ten distinct values of `v_45319(N)`. Each first fiber is represented by just one compulsory pivot axis in this count; different first fibers are disjoint. The ten packages require only zero-edge forests, Euler-slot-aware auxiliary pricing, or exact abundance arithmetic.

| `f` | Finite grid | Open pivot exponents |
|---:|---:|---|
| 18 | 3/7 excluded | 2,8,10,12 |
| 22 | 3/7 | 4,6,10,12 |
| 24 | 2/7 | 4,6,10,16,18 |
| 28 | 2/3 | 4 |
| 36 | 2/5 | 1,4,6 |
| 42 | 2/6 | 4,6,10,12 |
| 46 | 3/7 | 1,4,6,9 |
| 52 | 3/4 | 4 |
| 58 | 4/7 | 1,4,6 |
| 70 | 2/4 | 1,4 |

The exact standard-library run took 180.718 s. A [nested f28 packet](Deep28Replay.json) additionally closes two of seven legal exponents of the 49-digit root under the remaining `q^4` row, leaving `{2,4,6,8,10}`; this nested count is separate. A displayed decimal floor 2400 still requires and passed the strict integer test, not merely comparison of digit counts. The full list of pivots, excluded exponents, exact bounds, hashes and remainders is in the receipt.

## Separate `f=150` residual branches

Let `x=171318777253101916830673`, `s=57414129061492769051`, `r=3296382215889748553561417932621116209653`. The stage-one no-3 packet leaves `v_x=1`.

- On `3∤N, v_x=1`, the `v_s` axis excludes 4/11, leaving `{2,4,12,14,16,18,20}`.
- On `3∤N, v_x=1, v_s=2`, the `v_r` axis excludes `{6,10,12}` out of `{4,6,10,12}`, leaving only 4.
- On `3∣N, v_s=2`, the `v_r` axis excludes `{6,12}`, leaving `{4,10}`. The verifier independently checks that 5 is forbidden using exact abundance multiplication.

These three are hierarchical or assumption-split claims, so their sizes must not be added to the 26/57 headline. One shared 223-digit non-Euler leaf prices `v_r=6` in both `3` hypotheses, with verified floors 3730 and 3532. Its parent cyclotomic quotient had 232 digits and was composite. A bounded GMP-ECM run found the factor `224704243` in 6.08 s; the complementary 223-digit factor was then certified by a 24-level ECPP chain. The [three-axis exact receipt](Stage2F150Replay.json) took 6.203 s to replay and does not use ECM, PARI, or the network. A [deeper conditional receipt](Deep150Replay.json) further splits `3∤N, v_x=1, v_s=2, v_r=4` on prime `71136304962389` (three of six excluded), and `3∤N, v_x=1, v_s=12` on prime `2324348916183375199` (three of four excluded).

## Small first exponents

The [extended f4 receipt](SmallF4MinimalReplay.json) rules out three of the 34 legal finite powers of forced prime `27935336611728311`: 28, 70, and 72 (floors 2400, 2447, 2417; all strict integer results). For 28, large-leaf pricing alone reached 2391. A broad donor graft lost that large leaf's advantage and reached only 1512, whereas attaching just three suitable children to root 43 raises the certified floor to 2400 (exact lower bound greater than `3.902213 × 10^2400`). The [three-edge proof](SmallF4MinimalReplay.json) supersedes the [four-edge replay](SmallF4MinimalReplay.json). The raw size tail starts at 145. The [f2 receipt](SmallF2BoundaryReplay.json) starts from `σ(45319²)=3·127·5390701`, so 3 is forced, and the abundance lemma forbids 5. Of 87 legal finite powers of `5390701`, six are excluded: 78, 166, 170, 172, 173, and 176, with floors 2964, 2412, 2430, 2415, 2410, and 2451. The 166 and 172 cells use 13 and 6 local edges respectively. Its raw size tail starts at 354. These two axes are disjoint from the ten-axis headline, but neither touches its corresponding small-exponent bottleneck.

## Transfer protocol

1. Choose a forced pivot and enumerate its full finite legal domain from the exact rows; record the size cutoff. Compute auxiliary bounds **without** charging the fixed pivot in the other-root product, respecting the unique Euler slot.
2. For the residue, search for explicitly certifiable prime factors of `σ(p^k)` rather than growing thousands of unrelated edges. Select candidate branches by the actual legal exponent of the new root; Euler exponent 1 can erase much of the advantage.
3. If a large composite quotient is blocking more than one branch, run small local ECM first. A newly certified large complementary prime may simultaneously close multiple independently tested states. Keep the unremoved quotient in the base divisor even when its factors are unknown.
4. Certify every used prime and reconstruct every domain offline. Discovery services are not proof dependencies. Both forest implementations must agree on exact integers.

Replay from the workspace:

```powershell
$files = (Get-ChildItem Research/Key11x6/Stage2/F*Split0.json | Where-Object Name -NotLike '*Depth*').FullName
python -I -S -B Research/Key11x6/Stage2/VerifyStage2.py --repo . @files
$files = (Get-ChildItem Research/Key11x6/Stage2/F150Depth*.json).FullName
python -I -S -B Research/Key11x6/Stage2/VerifyStage2.py --repo . @files
```

The release verifier and its frozen dependencies are shared with the first batch; the two forest implementations share witness data and certified prime banks. New ECPP chains are replayed in affine and projective coordinates.
