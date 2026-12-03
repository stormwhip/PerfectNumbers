# Exact q10 f10.h226 exclusion

The [cold replay](Replay.py) excludes an odd perfect `N≤10^2400` with `19^46`, `Q46^10`, `4098026841288271^10` and `23^226` all exact, `Q46=(19^47−1)/18`. It does not assume an Euler location or another cell's closure.

The existing fixed donor factors `263294751611` and `141193246350353947949` leave **98,772,030,293** raw linear exterior progression terms. Holding other bounds fixed, the exact additional square-completion multiplier needed to empty every progression is **4,340,292,546,703**, set by return depth 143. One [public factor hint for the independent height-generated block](https://factordb.com/api?query=58856725331141846288481083043578545634724986237900530455698713587307039930457262018160555294134595067615796203231740271698334739030463369264630223908414947704232256551632219647396515681029740504812286150639682381715619417322957917244939479573754724160774536076903120391930028100081832632379866418630682541993) revealed `345041` and `92028788094294615772707089446163452893712194601507`. The replay proves they each have valuation one in the actual arithmetic residual using exact division. Deterministic MR64 checks the small factor; the [offline ECPP chain](Prime.json) checks the large one via the repository's standard-library verifier. The [existing donor archive](../ExteriorFactors/Primes.jsonl) is also independently authenticated and checked. No other factor or database primality claim is credited. The block prices are verified on disjoint supports and not stacked with weaker prices from the same block.

The improved price leaves **zero exterior terms**. The nonlinear replay checks 1,192 roots. Internal coverage uses 68 wide calls and 28 direct probes; 475 h212 lattice witnesses and three h210 direct bands suffice, without any later clipped archive or fresh lattice discovery. The f10 scoped inventory drops from 110 to **109**. No further height or parent is claimed.

```text
python -I -S -B Research/CHGN2400/F10Roof226/Replay.py 226
```
