# h=22: the remaining 3-present prefixes

At exact `7^18 P^22`, `P=4534166740403`, let `Z=134310838217021549640231207000497`. Following the [exterior Euler theorem](../H22/Proof.md), the Euler component has exponent one and base `q ≥ 2 P^11−1`, `q ≡ −1 (mod P^11)`. Every small prime in the following support deductions is therefore ordinary. This [minimal overlay](Minimal.json.gz) excludes the **whole** four 3-present subdomains `v_Z(N)=6,12,18,22`, with no restrictions on descendants. The latest [baseline](../H22Next/Packet.json.gz) handles all other open subdomains, including the 5-present and neither possibilities. The strict union, not the overlay alone, closes the first fiber.

```text
python -I -S -B Research/P7I00007/H22Audit/Overlay.py Research/P7I00007/H22Support/Minimal.json.gz
```

The [independent verifier](../H22Audit/Overlay.py) must report no remaining baseline paths and no open overlay leaves. Paired baseline SHA-256: `581b3d54ec03bef15dc403d1162c3a32181ba80750168289d5d42de78f810791`. Minimal packet SHA-256: `4ddb9214b42cd7fa0722912e6924be0b6d66b9448e289fd942a2e186c79078b2`. It contains 672 ECPP chains and no commands or discovery dependencies. A broader [eight-root overlay](Overlay.json.gz) also covers three-present `Z` exponents 2,4,10,16; it is unnecessary with the stronger baseline.

|`v_Z`|Additional support hypothesis|New absent primes checked|Edges|`log10` lower bound|
|---:|---|---|---:|---:|
|6|13 present|11,17,23,31,37,41,43,53|1562|2434.540941|
|6|13 absent|11|2682|2432.457845|
|12|none|none|2463|2418.876002|
|18|none|none|2466|2402.792942|
|22|none|11|2258|2409.448865|

**Small-support deductions.** Each branch starts with `3|N`, `5,19∤N`, plus its exact prefix and its listed certified forced ordinary roots (or independently declared support prime 13). Test a proposed absent small prime by supposing it present. Its exponent and each other compelled ordinary exponent are at least two, rounded upward to even if `v_r(σ(prefix))` is larger. At any node `I(N)≥∏I(p^e_min)`, since `I(p^e)` increases with `e`, and all factors have distinct bases. Price fixed components at their actual exponents. If this rational product exceeds 2, the supposition is impossible. For 3 or 13 when compelled but not fixed, branch over **all** even exponents through 6 and one tail `e≥8`. In each exact head include every checked small prime dividing its sigma; exclude known absence and fixed valuation overflow. The tail uses only the monotone abundancy bound, never a conjectural sigma. When every resulting branch fails, the proposed prime is absent. The order is immaterial to soundness when verified deductions are accumulated; each is tested relative to already established facts. The [discovery rule](Rules.py) and [independent exhaustive grid](../H22Audit/Lookahead.py) use different implementations; only explicitly recorded deductions are needed. `Z^6` splits on 13, covering both alternatives; no 13 ban is imposed globally.

**Forest endgame.** Each endpoint is checked from its own realized forced roots, never borrowing ones from other exponents. All 5 lists are disjoint, acyclic, single-owner forests in their own branch. Conditional edges charge only actual divisibility by the parent’s sigma, including correct valuations; exact roots, outgoing nonsupport cofactors and the exterior Euler reserve are handled as in the [baseline verifier](../H22Audit/Check.py). Logs are not used for exclusion. The independent checker recomputes every prime proof, conditional lower bound, local ban, coverage split, and strict comparison `N > 10^2400` from integer inputs. WSL bank lookups, sibling donor reuse, and PARI/GP are discovery aids only.
