# Assisted fixed-Euler residuals under `(7,24):f2:g1`

The [Round 10 fixed-Euler split](../Round10/TwoEuler.md) and its exact nested packets leave only named third/fourth paths. The [search](EulerNarrow.py) refines five such paths using mandatory and actual minimum-witness output factorizations. The [packet producer](EulerNarrowPack.py) binds the original third/fourth pivots and cold-checks all exact inequalities through the existing two independent integer recurrences.

- [First](EulerNarrowFirstPacket.json): `h2:k18` closes by a direct forest at floor 2421.
- [Six](EulerNarrowSixPacket.json): `h6:k4,k6` close by direct forests at discovery floors 2415 and 2406; in union this completes `h6`.
- [Ten](EulerNarrowTenPacket.json): `h10:k4` closes at exact floor 2400 with an integer strictly above the cap; in union this completes `h10`.

The remaining branch `h2:k16` has a fifth split at the compulsory prime `563514557`, with 38 exact compatible heights and strict bare tail 189. The [fifth packet](EulerNarrowFifthPacket.json) leaves only `l=12,18`; [l12](EulerLastTwo.md) closes directly. At `l=18`, the [sixth screen](EulerNarrowSixth.py) found a complete 69-height domain on forced `2551`, strict bare tail 394: 67 forest leaves and two exact arithmetic contradictions (`20,146`). The [sixth packet](EulerNarrowSixthPacket.json) and [receipt](EulerNarrowSixthReceipt.json) cold-check this entire scope. The final sixth height 6 passed strictly (discovery floor 2405). In matching-domain union these additions complete `h2`.
