# Round 11: assisted `(7,24)` only

The original canonical key has 43 exact compatible first heights, with a separately verified strict size tail. The full key stays open until the final exact paths under both `f=2` and `f=18` are discharged. This round does not address any autonomous CGTD objective or any other key.

- `f2:g1`: [direct refinements](EulerNarrow.md), [h42](EulerFortyTwo.md), [h28/h40](EulerExtra.md), and [the fixed fifth-height refinement](EulerLastTwo.md).
- `f2:g18`: [h2/h16/h22](EighteenNarrow.md) and [complete h28](EighteenTwentyEight.md).
- `f18:g6`: [nested complete h22 and h30](SixNested.md), [complete h60](SixUnsplit.md), and further targeted continuations. The whole second stays open.

The [isolated composer](AssistedEleven.py) replays the historical and assisted inputs. Use `--require-key` to fail closed if any original first height remains. No formal ledger file changes.
