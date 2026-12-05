# Assisted `(7,24):18:g=12` exact conditional fibre

**Complete `g=12` conditional sibling.** The [complete packet](EighteenTwelveCompletePacket.json) and [receipt](EighteenTwelveCompleteReceipt.json) verify 65 strict forests and one arithmetic terminal, with no unresolved third height. The minimum decimal floor is 2400, strict. The isolated cold replay used 549 exact ECPP subjects and passed in 132.98 s. This advances the inherited `f=18` union to 11/13 whole second fibres before any separate work on `g=6,10`. No new whole first or key is claimed here.

Scope is the known `f=18` fibre with `g=v_P(N)=12`, `P=1459180622460730357595416187071631`, for odd perfect `N≤10^2400`, `7^24∥N`, `19∤N`. The verified compulsory third pivot is `z=1254553`. Its exact live heights under `(19,)` number 66; its strict bare tail starts at 186. The [cold replay](EighteenTwelveReplay.py) verifies ordinary exact forests with [AutoAbsence](../Round7/AutoAbsence.py), then independently regenerates the original domain and inserts verified arithmetic terminals. No input arithmetic claim is trusted.

## Separate arithmetic and search gains

- [Local arithmetic](EighteenTwelveArithmetic.py) closes exactly `h=29` in the whole initial 66-height scan without a forest. At this exact height the Euler slot belongs to `z`; fixed outputs force `3²·11²·31²·61²·71²·163²·181²·443²`, which together with `7^24` are overabundant. The program also tests 701 if forced (redundant here). Within the surviving original domain this screen identifies 20 branch-local bans of 5 and three bans of 3 (`h=54,64,69`); these are not whole-height closures. The emitted absence consequences alone are not consumed by standard forest replay unless it can independently derive them.
- [Mandatory ECM](EighteenTwelveECM.py) on the 1293-bit residual of the fixed `σ(P^12)` tried `B1=115000,200000,340000` with 150 s Linux caps, then `B1=42000,65000` with 100 s caps. Each ended by timeout with no proper divisor. These are discovery limits, not roughness guarantees. A bounded direct forest was also nonstrict at floor 2204.
- [Screening](EighteenTwelveSearch.py) all 66 exact children and preserving only weak cases left `h=10,12` as the last remaining. The [63-forest partial packet](EighteenTwelvePartialPacket.json) independently records those two residual heights plus the verified arithmetic terminal 29.
- Preserving the `h=12` forest crossed the exact cap at decimal floor 2400 in 27.287 s on the last pass. For `h=10`, bounded local GP `factor()` split the 199-bit residue of `σ(z^10)/23` after earlier unsuccessful ECM. The exact split is `230523756162892581328135775261 × 1821574574353297293646623439241`. Both were rechecked as actual forced roots, not mere labels. In the preserved search, adding those factors brought the initial 2220 bound to a strict candidate at floor 2419 in 8.126 s. Their primality is independently checked if retained by compaction. The [factor input book](EighteenTwelvePariFactors.json) also records the independent GP split of the 228-bit fixed residue on `h=12`.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round10'
python -I -S -B "$d/EighteenTwelveReplay.py" "$d/EighteenTwelveCompletePacket.json"
```
