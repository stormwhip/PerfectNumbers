# Round 3: three first fibers of the open singleton `(13,4)`

Let `N ≤ 10^2400` be odd perfect, in the canonical scope `13^4 || N`, with `19,7,11,31 ∤ N`. Its exact root output forces `30941 = σ(13^4)`. This work excludes **all candidates with `v_30941(N) ∈ {22,40,77}`**, without fixing the Euler role, other supports, or their valuations. The disjoint inherited/new union therefore grows **71/122 → 74/122**; 48 first values remain. The singleton **`P13_I00002` remains open**, and the formal ledger is unchanged.

## Full domain and strict proof

The [archival canonical replay](../../Dec04Frontier2400/Root1304/Replay.py) reconstructs the full arithmetic-compatible first domain and the strict monotone size tail starting at `f=534`; it verifies its ten Dec04 additions and pins the prior 61-fiber union according to the [archive's stated evidence boundary](../../Dec04Frontier2400/Root1304/Proof.md#L7-L17). Our [cold replay](RareReplay.py) actually invokes that archive, requires every new first fiber to be in its complement, and matches the published [open singleton](../../P19I00006/OpenFrontier.json#L156-L162). It also replays both archived f150 refinements and checks the canonical seed for every use of their descendants. No coverage total is inferred from the number of search leaves.

For each new forest, the verifier authenticates all named primes, checks that its roots are forced by exact sigma outputs, validates unique ownership and acyclicity, and takes the minimum across all admissible exponents and Euler placements. The stock Compose and independent absence-aware integer recurrences independently compute the same lower bound and require it to be **strictly greater than** `10^2400`; decimal floors are descriptive only. Unnamed cofactor mass stays in the prepaid divisor, with no primality, squarefreeness, or complete factorization assumption. At each new forced pivot `q`, if `v_q(D)=a`, the bare tail is checked from `X D q^(h−a)` against the exact bound; otherwise the entire finite directly compatible set is reconstructed. A partial split credits only its individually certified descendants.

## New f150 descendants (not additional first fibers)

Here the second pivot is `498301`, and the baseline exhausts **14 of 27** second values. Its exact scope is `13^4, 30941^150`; write `h=v_498301(N)`.

| Exact second value | New result |
|---:|---|
| 12 | The only inherited residual, `v_33670587386901396481675354750083812003=2`, is closed, completing `h=12`. |
| 34, 48 | Each entire exact second value is closed by one strict forest. |
| 52 | Forced pivot `75779348534959403753`, directly compatible domain `{4,6,12}`; all three exact children close. |
| 16 | For third pivot `18132126970886254222432971875539168655328508228949351`, third height `4` closes. Third height `2` splits on `6238738000693961756401718337214853`: only height `2` of `{1,2,4,5,8,10}` remains. |
| 42 | On `20427169357741`, the full domain is `{2,6,10,12,16,18,20,22}`. Only `6,12` remain; both further split on `9455489387`, with only height `10` remaining in each. |

Thus `f=150` covers **18/27** second values, leaving `{4,6,16,22,28,30,36,42,46}`. The `h=16` and `h=42` descendant proofs are not added to that 18.

## Why select this singleton?

Read-only local branch divergence showed only the separate `(3,12)` Edge47 work and two local descendants for `(19,18)`, already closed in the branch ledger; neither was a candidate. The suggested high-exponent singletons had no small certified full residual: `(3,856)` had [narrow full-multiplier exclusions only within the external first-Euler class](../../UnifiedEvening2400/MethodCoverage.md#L37-L41); `(7,808)` had [no certified named first pivot](../../FlashOvernight2400/Keys7low/Proof.md#L102-L113); `(13,618)` had a [`133…532` projection under a two-distinct-factor premise](../../Dec04Frontier2400/Readme.md#L137-L139); and `(31,466)` still had [conditional Euler cuts and anonymous block facts](../../FlashOvernight2400/Keys312/Proof.md#L103-L114). None warrants a small exhaustive census of its actual domain.

A two-pass cheap screen (historical labels and small primes, no fresh factorization) over all 51 outstanding first values put 16 below decimal floor 500, 24 at 500–999, and 11 above or equal to 1000; the top three were `77:1564, 40:1530, 156:1405`. Targeted factoring of exact sigma rows and feeding actual new owner edges back into the weakest recurrence path closed `77` and `40`, but `156` stalled at 1405 with no named root. A deliberately weak control, `f=22`, started at floor 202 on historical labels yet closed after new root discovery; two other low controls `f=1,2` only reached 217 and 299 after ten growth passes. This shows that rank helps choose work but misses first fibers with large accessible factor chains. Bounds in this paragraph are discovery diagnostics, not exclusions. Bounded native V22 control trials at `f=150:h52,h42` both produced `OPEN` under five search seconds; small complete forced-pivot splits, not a longer native run, supplied the useful exact certificates.

## Reproduction

```powershell
$d = 'Research/CounterexampleGuidedTheoremDiscovery/Round3'
python -I -S -B "$d/RareReplay.py"
python -I -S -B "$d/RareTests.py" -v
```

The [packet](RareCertificate.json) contains 111 offline ECPP subjects and 30 strict forest witnesses; its LF-normalized SHA-256 is `d75c43c3c5c2efb87f9672c665a5b76ad5c4228451be79339998d5a4f7e8ccac`. The [receipt](RareReceipt.json) records the exact residuals. The compacted first-fiber floors at `22,40,77` are respectively `2400,2404,2402`; the floor-2400 witness passes the strict integer test. [Discovery](RareGrow.py) and [packing](RarePack.py) are optional and not imported by the verifier. A Windows cold run including the inherited archive checks took 210.4 seconds wall time under shared host load. Acceptance needs no network, PARI, SymPy, or executable producer.
