# Independent h=46 exclusion, including i=37 and 38

For an odd perfect N ≤ 10^2400 in the (7,18) shard, use the shard hypothesis `19 ∤ N`, `7^18 || N`, and assume `P^46 || N`. The antecedent window lemma `../Windows.py` has been replayed: the Euler prime q has exponent one, lies outside both fixed sigma outputs, and satisfies `q ≥ Q_i=2P^i−1` for `37 ≤ i ≤ 45`. Exteriority also follows directly for these windows: `q ≡ -1 mod P`, `q ≡ 1 mod 4`, `P ≡ 3 mod 4` imply `(P/q)=-1`, incompatible with `P^47 ≡ 1 mod q`. The fixed 7-output is `419P<q`.

Put `X=7^18 P^46`, `T=48658061674967`, `W=1292257026677746499683`, `A=σ(P^46)/(TW)`. Both divisions are exact and every named node, including roots `419,T,W`, is prime and coprime to X and A. Since `σ(7^18)σ(P^46)` divides `2N` and is odd, the roots and A divide N. No assumed squarefreeness or primality of A. The roots and all named primes are smaller than Q_37, hence ordinary whenever present. The case `3|N,5|N` is impossible because the abundancy of `7^18*3²*5²` already exceeds 2, with 3 and 5 both ordinary here. Thus either 57 or 95 has no prime factor in N. This inclusive case cover does not assume that 3 or 5 is present.

## Simultaneous costs and multiplicity

Let S be the set of all 583 named nodes. For an actual N, activate the three roots and traverse the unique-owner edges: an owned child c is activated if it divides `s_z=σ(z^e)` for its active parent's actual exact exponent e. All activate at most once; odd `s_z | N` forces child presence and its even ordinary valuation. For each explicitly priced active input z, repeatedly remove all factors shared by `s_z` and `2 X A ∏_{v∈S} v`, producing `b_z`; only do this when `s_z<Q_37`. One may omit any output (take `b_z=1`). Then the **product** of all `b_z` divides N: by multiplicativity, `∏ s_z | σ(N)=2N` across distinct exact prime powers, and all factors are odd. This is a valuation sum, not a maximum: if two outputs share a prime, σ(N) supplies the sum of their valuations. The product of stripped outputs is coprime to the full named-input support, X, A, and q (every individual charged output is smaller than q). Thus `X A q (∏ z^e)(∏ b_z) | N`; in this statement the input product is over distinct activated nodes, not including X. There is no need to certify coprimality between any pair of output factors, or to exclude q from an uncharged output.

The calculation is bottom-up, with one `best` initialized to `10^370` per node. At each even exponent with `z^e < best`, check odd `s_z<Q_37`, discard `s_z` divisible by a forbidden prime, activate all owned children dividing `s_z`, and minimize input times the child lower bounds times the stripped output. For exponents skipped because the input is already large, `z^e≥best` suffices without charging outputs or descendants. The fixed cap is itself only a conservative lower-bound cutoff: if it survives the scan, every eligible exponent either produced at least the cap or has input alone ≥ cap. Once the running best falls, the monotone input tail still suffices. `s_z<2*10^370<Q_37` follows also from the initial cap. The two root-cost products are size bounds, not claimed to be divisors.

## Results and reproduction

```
python -I -S -B Research/P7I00007/Windows.py
python -I -S -B Research/P7I00007/H46Audit/Replay.py
```

The second command imports no repository or third-party code and does not consult Joint's window table or H46Next's computed costs. It uses only forest edges, Pocklington rows and the two historical ECPP evidence books. It verifies the prime chains independently via affine right-to-left elliptic multiplication, Pocklington and deterministic MR64; computes each even sigma by `s_{e+2}=z² s_e+z+1`; and compares exact lower bounds with `10^2400`. It never uses factor-discovery `seen` or probable-prime answers. Primality verification used 634 distinct MR64 subjects, 54 ECPP subjects and 31 Pocklington subjects including recursive dependencies. 2101 and 1524 even-exponent trials cover the two branches. See `Result.json` for exact root lower bounds.

| forbidden | floor log10 of N lower bounds, i=37 through 45 |
|---|---|
|3 and 19|2404, 2417, 2430, 2442, 2455, 2468, 2480, 2493, 2506|
|5 and 19|2407, 2420, 2433, 2445, 2458, 2470, 2483, 2496, 2508|

Thus **every h=46 window is excluded**, independently of the earlier i=37/38 CRT, named-supplier and per-window Hensel searches. The conclusion excludes this valuation fiber only, not the full shard.
