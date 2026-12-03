# h32 paid exterior reserve checkpoint

The new [offline prime certificate](H32OwnerRegistry.json) authenticates the 36-digit owner `139865333555215418414870895127016861`, dividing the fixed output `σ(42409^10)` and the actual demand of `42409^32`. Paying it fills the entire anonymous `Φ11(42409)` block, increasing the known-owner lower cost without changing the exact input rows. [H32Preflight.py](H32Preflight.py) with `--paid` checks all named owners, exact output, cyclotomic products and parity reserve.

The conservative solo exterior projection decreases from 465 to 376 coordinates, with zero named emitter coordinates in both. The large peeled `Φ19(T)` carrier goes from 420 to 319 eligible coordinates (53,101 to 29,299 compatible return occurrences), including 10,406 occurrences where direct top-up ensures `r<H`. The remaining `Φ33(42409)` carrier has 72 coordinates / 2,791 returns. The completely fresh emitter still has 33 coordinates / 598 returns. These role counts overlap and do not close the cell. The separate [interior checker](H32Interior.py) with `--paid` also pays the certified 16-bit owner `55639`: strict named/nonlinear floor 2554; interior pairs 127 → 119 by 66,530 divisions.

The full factorization of `Φ33(42409)` is `67 · 55639 · 3832039673364211 · 24789415294654435103032063407488683244488101847716996375664078980700207`. The last factor has an offline ECPP chain in the same registry; the other factors are certified by deterministic 64-bit testing. The checker verifies the product `Φ33(42409)·σ(42409^2)·σ(42409^10)=σ(42409^32)`. All secondary output factors can therefore be assigned to named roles in the `--fully-paid` variants. The named/nonlinear floor is then 2726 and **all interior linear positions disappear**. The fully paid exterior pass derives 149 solo coordinates, zero viable named or entirely fresh emitter, and only 56 carrier coordinates with 516 joint compatible returns, each with strict top-up and `r<H`.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H32Preflight.py --paid
```
