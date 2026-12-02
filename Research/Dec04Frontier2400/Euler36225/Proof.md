# Six complete conditional Euler exponent slices for (3,6)

For the canonical exact prefix `(3,6),(1093,2),(398581,h)`, with `h` equal to **102 or 108**, the Euler exponent can be **neither 185, 189, nor 225**. This excludes those three exact exponents at each of the two heights. It **does not** exclude all Euler exponents, close either complete `h` branch or the canonical key, or change a cap.

The [stock census and replay](../../ProofTreeV22/Euler36Lower.py) supplies the finite prime-base domains and earlier exact contradictions. Both original packets ([Lower](../../ProofTreeV22/Certificates/Euler36Lower.json), [Next](../../ProofTreeV22/Certificates/Euler36Next.json)) were cold-replayed with exit 0 and are pinned by their existing LF-normalized SHA-256 digests. The new graft rechecks the hashes and the exact `kind=open` subsets, without modifying the prior ledger. In particular `q=5` at `α=225` was already removed by the historical Fermat proof and contributes no new credit. The other exponents in the old census, including `α=221`, are unchanged.

| `h` | Exact `α` | Prior residual Euler bases `q` | New verified | Open after union |
|---:|---:|:---|---:|:---|
| 102 | 225 | 73, 157, 193, 229, 313 | 5 | none |
| 108 | 225 | 73, 157, 193, 229 | 4 | none |
| 102, 108 | 185 | 421 at each height | 2 | none |
| 102, 108 | 189 | 397 at each height | 2 | none |

Each new proof is a stock V22 tree with four exact rows `(3,6),(1093,2),(398581,h),(q,α)` and the canonical forbidden bases `7,11,13,19,31`. The [offline registry](Registry.json) supplies proof-grade ECPP where needed. The default [replay](Replay.py) requires exactly all **13** new cells, including the **nine** `α=225` cells, and emits the [complete JSON-lines receipt](Receipt.jsonl). For full cold replay of inherited and new evidence:

```text
python -I -S -B -X int_max_str_digits=0 Research/ProofTreeV22/Euler36Lower.py
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Euler36225/Replay.py
```

## The last cell: `(h,α,q)=(102,225,193)`

The first donor tree left 101 open endpoints all sharing exact `652394201^6` and `14454283^4`. Factoring these two exact outputs supplied `44984850653`, `56306526599`, and the ECPP-certified `30439361065018769927325505285981` from `Φ₇(652394201)`, and `106961`, `173651`, `10953084001`, `214559171` from `Φ₅(14454283)`. The [factor helper](HardFactors.py) checks both products and supplies them only as discovery hints. The accepted [whole cell tree](Certificates/H102A225Q193.v22) replayed with 22 closed leaves and no open ones; no unproved primality or partial donor tree was used.
