# h32 paid exterior reserve checkpoint

The new [offline prime certificate](H32OwnerRegistry.json) authenticates the 36-digit owner `139865333555215418414870895127016861`, dividing the fixed output `σ(42409^10)` and the actual demand of `42409^32`. Paying it fills the entire anonymous `Φ11(42409)` block, increasing the known-owner lower cost without changing the exact input rows. [H32Preflight.py](H32Preflight.py) with `--paid` checks all named owners, exact output, cyclotomic products and parity reserve.

The conservative solo exterior projection decreases from 465 to 376 coordinates, with zero named emitter coordinates in both. The large peeled `Φ19(T)` carrier goes from 420 to 319 eligible coordinates (53,101 to 29,299 compatible return occurrences), including 10,406 occurrences where direct top-up ensures `r<H`. The remaining `Φ33(42409)` carrier has 72 coordinates / 2,791 returns. The completely fresh emitter still has 33 coordinates / 598 returns. These role counts overlap and do not close the cell. The separate [interior checker](H32Interior.py) supports an optional `--paid` pass, which pays the additional certified 16-bit owner `55639` as well.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H32Preflight.py --paid
```
