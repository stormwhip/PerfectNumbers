# Exhaustion of previously expanded parent `42,2,58`

The [frozen residual](../../GeminiMorning2400/Key7x12/Residual4.json) had exact `h∈{4,6,10,12}` at pivot `489769993189671059`. After the previously accepted [coverage manifests](VerifyOldLive.py), the only live exponents are `h=4,6`, both among the separate [106 old-explicit cells](FrozenOld106.json). There is no overlap with the 1,069 newly expanded obligations or with the [old `42,2,42` proof](Old42Proof.md).

Under canonical `(7,12)` and the fixed exact rows `(7,12),(16148168401,42),(173,2),(3,58)`, the [new certificate](Old58Exact.json.gz) (SHA-256 `cecac04069664bb158decaae1cde41ed46007f50076157e6e871b1ebfa2c0b26`) checks:

- For `h=4`, the compulsory second pivot is `14838719937203868848850500506716523518922675219564546603981`. The strict tail starts at `k=25`, with 21 finite arithmetic rejects; only `k=1,6,10` remain after those rejects. Strict forests close `k=6,10`. For Euler `k=1`, exact optional support of `(11,13,17,23)` partitions all 16 masks: five have strict forests, and eleven are rejected by exact size/abundancy. The formerly limiting `13`-present mask is strict at decimal floor **2679**.
- For `h=6`, the compulsory second pivot is `2505051879696101784446736308957057983399568618014258494724914460625463048799405009853287874873101`. The strict tail starts at `k=15`, ten finite values are rejected, and strict forests close each of `k=1,2,5,6`, including both eligible Euler cases.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyOldLive.py Old42Exact.json.gz Old58Exact.json.gz
```

This command verifies the pinned prior manifests, validates every proof under the actual exact rows, rejects overlap in the two receipts, and recomputes the old-explicit ledger **106 → 102** with **two** newly completed parents. [ResidualOld102.json](ResidualOld102.json) lists the other entries. The optional-factor and graph discovery machinery and outside services are not used in replay. No key/shard closure is established.
