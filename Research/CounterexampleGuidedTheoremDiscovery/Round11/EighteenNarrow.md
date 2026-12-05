# Assisted `f=2, g=18`: exact h2/h16/h22 follow-up

The [Round 10 End receipt](../Round10/TwoEighteenEndReceipt.json) left exact fourth residuals `h=2:k=[12,16]`, `h=16:k=[4]`, `h=22:k=[2,4,6,10]`. The separate third `h=28` is outside this scope. All discovery is targeted and assisted; proof uses the [Round 6 explicit LowTwo adapter](../Round6/LowTwo.py).

## Certified `h=22` closure

The [h22 packet](EighteenNarrowH22Packet.json) has 517 independently verified ECPP subjects, and replay leaves no fourth remainder. Its SHA-256 is `e0098f95615b1cbdb7e5daa34b105b6395aac373d2a23dc845e4a8242bf1f967`. The fourth pivot is `544554774832529`, original domain size 28, strict bare tail 78. The three new direct forest floors were `2405` at `k=2`, `2455` at `k=6`, and `2707` at `k=10`. Output factors for these rows were found by ECM and independently certified; public FactorDB data provided an additional comparison. The fourth height `k=4` was split at `87935913948426514440978357111118735859076644783286090117541`, with strict bare tail `19`. All six exact fifth heights passed dual replay:

| Fifth height | 1 | 2 | 4 | 5 | 6 | 9 |
|---|---:|---:|---:|---:|---:|---:|
| Decimal floor | 2544 | 2401 | 2536 | 3036 | 2727 | 3554 |

## Certified `h=2` closure

The [h2 packet](EighteenNarrowH2Packet.json) and [receipt](EighteenNarrowH2Receipt.json) check 863 ECPP subjects and close the whole third height, with SHA-256 `ed1266ef028ed6933d7d4eef3a2670f27b596247d12b2964de974fb6eee0c711`. At fourth pivot `1136663872160941` (tail 97), the residual `k=12` closes by a direct forest whose exact integer bound is strictly greater than the target (decimal floor `2400`). The `k=16` residual closes through all 51 fifth heights at pivot `2551`, strict bare tail `285`; the last fifth height `2` passes at floor `2402` after witness ECM.

Together with End, these two packets remove `h=2,22` from the third remainder. They do not alone close `g=18` or `f=2`.

## Certified `h=16` closure

The [h16 packet](EighteenNarrowH16Packet.json) and [receipt](EighteenNarrowH16Receipt.json) passed dual replay with 1053 ECPP subjects and SHA-256 `63dcd886f1590e588623af1371d1843688dcafe96b62dd5415abfbae5586ade6`. Together with End and the h2/h22 certificates, the only remaining third height is `h=28`, outside this scope.

The fourth pivot `1931021691796915832669668103` has tail `46`, and End leaves only fourth height `k=4`. The fifth pivot `28571` has tail `232`, with the exact original fifth domain consisting of all even heights `2..114` (57 values). The last discovery residual `j=2` rose from 2133 to an exact strict inequality with floor `2400` by factoring additional witness-row cofactors. In particular, the earlier unsplit output of `(16521679011634708839528313,4)` acquired the prime labels `967582005395381` and `7000615948673124733247240709620129829719327593272120351392256947509259883807244962851`; the proof rechecks these labels and does not assert that the parent compulsory cofactor was factored. Public hints from [FactorDB](https://factordb.com/) were independently checked for exact divisibility and primality before use in a proof.

```powershell
$r='Research/CounterexampleGuidedTheoremDiscovery'
foreach ($h in (2,16,22)) {
    python -I -S -B "$r/Round6/LowTwo.py" "$r/Round11/EighteenNarrowH${h}Packet.json"
}
```
