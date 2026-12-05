# Assisted `f=2, g=18` third-domain investigation

This is scoped to canonical `(7,24)`, `19 ∤ N`, `N ≤ 10^2400`, `31280679788951^2 ∥ N`, and `4272842480606632570224757^18 ∥ N`. It is not an end-to-end autonomous run. The cold proof uses the [explicit LowTwo arithmetic adapter](../Round6/LowTwo.py).

The exact mandatory output factorization known here is `σ(4272842480606632570224757^18)=4637·58395133·R`. Both small factors are proven prime; the remaining composite `R` has 432 decimal digits (1435 bits) and stays as compulsory output mass, not as a prime root. No additional compulsory factor was found by the bounded ECM batches at `B1=350000` and `1150000`, or by the bounded p−1/p+1 runs. The direct decimal floor improved from 1679 to 1794 after witness ECM but did not cross the target. The selected third pivot is `58395133`, with 67 originally compatible heights and strict bare tail `189`. At third heights `29,65,89`, exact prefix abundance gives a contradiction independently of the forest.

The third height 10 is closed via fourth pivot `242379211304483423631723211862498318305529530513365517296150785557477`. Its exact fourth domain is `[1,2,4,5,6,8,9,10]`, with strict bare tail `21`; all eight forest inequalities passed cold replay.

The validated [packet](TwoEighteenPacket.json) and [receipt](TwoEighteenReceipt.json) use 818 ECPP subjects and have SHA-256 `89e31dd4eb8eca5547e8be25ee386766cb447ef6dc2cf157f810fd144b6104bc`. They close **60 of 67** whole third heights and leave `[1,2,12,16,22,28,30]`. Within that residual the packet also narrows `h2:k=[2,12,16]` and `h12:k=[2,4,6,8,10,12]`. The [final expanded packet](TwoEighteenEndPacket.json) and [receipt](TwoEighteenEndReceipt.json) passed cold dual replay with 1089 ECPP subjects and SHA-256 `ff6d8b451c605a6a9a5b5a55cd9d9f4f853e5ed336b932b1e0adaa59b5a66a48`. They close **63 of 67** whole third heights, including `h1`, `h12`, and `h30`, and leave exactly `[2,16,22,28]`. The remaining narrowed fourth domains are:

| Third height | Fourth pivot | Bare fourth tail | Remaining fourth heights |
|---:|---:|---:|---|
| 2 | 1136663872160941 | 97 | 12,16 |
| 16 | 1931021691796915832669668103 | 46 | 4 |
| 22 | 544554774832529 | 78 | 2,4,6,10 |
| 28 | not split in the packet | — | — |

The best direct `h28` floor reached only 2099; no factor was found of its 218-digit residual by the bounded ECM pass up to `B1=1400000`. At `h16` the public factor hint `1931021691796915832669668103` was obtained from [FactorDB](https://factordb.com/) and used only as a discovery input; cold proof labels are independently certified. No whole `g=18` is claimed.

```powershell
$r='Research/CounterexampleGuidedTheoremDiscovery'
python -I -S -B "$r/Round6/LowTwo.py" "$r/Round10/TwoEighteenEndPacket.json"
```
