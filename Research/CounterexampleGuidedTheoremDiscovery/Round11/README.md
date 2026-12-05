# Round 11: assisted `(7,24)` only

**The full canonical key is closed by assisted proof.** The [proof and reproduction instructions](Proof.md) and [independent cold receipt](KeyProofReceipt.json) cover all 43 exact compatible first heights and the separately verified strict size tail. This round does not claim any autonomous CGTD result, shard, or other key.

- `f2:g1`: [direct refinements](EulerNarrow.md), [h42](EulerFortyTwo.md), [h28/h40](EulerExtra.md), and [the fixed fifth-height refinement](EulerLastTwo.md).
- `f2:g18`: [h2/h16/h22](EighteenNarrow.md) and [complete h28](EighteenTwentyEight.md).
- `f18:g6`: [nested complete h22 and h30](SixNested.md), [h60](SixUnsplit.md), [h2 and h72](SixLastUnsplit.md), [h46](SixFortySix.md), [last low leaves](SixLastLow.md), and [final nested supplement](SixLastNested.md). The release union closes the whole second fibre.

The [isolated composer](AssistedEleven.py) replays the historical and assisted inputs. Use `--require-key` to fail closed if any original first height remains. No formal ledger file changes.
