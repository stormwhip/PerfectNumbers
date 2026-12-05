# Final unsplit f18:g6 work: complete h72 and h2 proof extension

**Whole `h=2` also cold verified after both disjoint handoffs.** The [complete packet](SixLastUnsplitTwoCompletePacket.json) and [receipt](SixLastUnsplitTwoCompleteReceipt.json) cover all 68 fourth heights, with 72 strict terminal forests (including the nested leaves at `k=6`) and five independently checked arithmetic terminals. The proof uses 964 exact ECPP subjects. This report alone does not claim a whole `g=6`, first, or key.

Scope: odd perfect `N≤10^2400`, `7^24∥N`, `19∤N`, first `v_31280679788951(N)=18`, second `v_1459180622460730357595416187071631(N)=6`. This report concerns only `h=v_129641(N)∈{2,72}`. Earlier results are not edited.

## Whole h72

The [standard packet](SixLastUnsplitSeventyTwoPacket.json) and [cold receipt](SixLastUnsplitSeventyTwoReceipt.json) close all of `h=72`, strict floor 2401, with 527 exact ECPP subjects. The [targeted witness script](SixLastUnsplitWitness.py) recomputed the actual minimizing witness at the earlier nonstrict floor 2359, yielding exactly three composite candidate components in the specified bit interval (79,169,287 bits). Both bounded ECM and PARI independently found the same seven proper, divisibility-rechecked prime labels. With those hints an inherited [masked forest search](SixLastUnsplitSearch.py) crossed the exact cap in 30.271 s. The standard replay requires agreement of both integer recurrences.

## Finite h2 fourth split

The exact forced pivot is `84456877`, with 68 compatible fourth heights and strict bare tail at 192. The [specialized cold replay](SixLastUnsplitReplay.py) authenticates five arithmetic leaves via the existing [local proof](SixUnsplitLocal.py), not via a claimed input terminal. Its normalized receipt uses `strict_arithmetic:true` only after recomputing the closure from exact inputs. The same-axis [packet producer](SixLastUnsplitTwoPack.py) uses ordinary portable forests, independently checking local absence masks as part of the replay.

- Successive partial runs proved 47, then 57, then 59 fourth heights by direct forests. Preserved direct searches on `k=12,30` crossed with strict discovery floors 2401 and 2401, at 45.333 s and 19.766 s respectively. Five further heights closed by arithmetic.
- The handoff adds `k=1,2` at strict decimal floors 2400 and 2410, leaving exactly `{6,10}`. The [r6-two packet](SixH2DeepPacket.json) supplies those two remaining disjoint fourth branches (one nested). The [same-axis composer](SixLastUnsplitJoinHandoff.py) rejects an overlapping or mismatched pivot tree and cold replays the resulting proof, including its five local arithmetic terminals.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round11'
python -I -S -B "$d/../Round7/AutoAbsence.py" "$d/SixLastUnsplitSeventyTwoPacket.json"
python -I -S -B "$d/SixLastUnsplitReplay.py" "$d/SixLastUnsplitTwoCompletePacket.json"
```
