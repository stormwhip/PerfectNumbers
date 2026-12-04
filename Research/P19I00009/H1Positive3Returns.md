# Global return bound for the fixed 3-adic receiver

At each live positive height `e`, all nonfixed primes are ordinary. For `p≡2 (mod 3)`, the odd number of terms in `σ(p^h)` gives no factor 3. For `p≡1 (mod 3)`, LTE gives `a=v3(σ(p^h))=v3(h+1)`, so `h≥3^a−1≥2a`. The nonfixed returns sum to the exact gap `e−v3(out)`.

Choose a cutoff `L`. Each emitting prime `p≥L` costs at least `L^(2a)`. For each eligible distinct prime `p<L`, allow its greatest possible discount from that bound: `min_{a≥0} p^(3^a−1)/L^(2a)`. This minimum is reached just before the successive ratio `p^(2·3^a)/L²` first becomes at least one. Multiplying every small-prime discount is conservative even if some primes are absent or emit nothing. Multiply by the exact fixed size `X` only; no unpaid-output factors or previous bounds are charged a second time.

[The verifier](H1Positive3Returns.py) binds its domain to the separately replayed [positive-height screen](H1Positive3.md). The [exact receipt](H1Positive3ReturnsReceipt.json) excludes **167** of its **224** heights by integer comparison. The **57** survivors are listed individually; the largest is 250. This does not affect `v3=0` and does not close the cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1Positive3Returns.py --check
```
