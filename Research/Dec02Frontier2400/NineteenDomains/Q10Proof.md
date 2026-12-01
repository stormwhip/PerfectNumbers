# `(19,46)`, `q^10`: unconditional exact joint-grid refinements

Let `q=σ(19^46)`, `A10=4098026841288271`, and suppose `v_q(N)=10` in a hypothetical odd perfect `N≤10^2400` with `v_19(N)=46`. Both `A10` and 23 are forced by exact divisibility of `σ(q^10)`; both are `3 mod 4`, so exact valuations `f=v_A10(N)` and `h=v_23(N)` must be positive even. This packet excludes its listed cells **for every Euler prime and exponent**, unlike the older price table restricted to `alpha>=5`. It closes neither `q^10` itself nor the `(19,46)` key or shard.

## Replay and scope gate

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/NineteenDomains/VerifyQ10.py --repo .
```

The verifier locally checks fixed primality and all 3834 possible raw pairs (1897 size, 2 inner inconsistency, 1935 directly live). It also runs the frozen `FinalNight2400/TenNext/Verify46.py`; the eight high `f>=22` children with 401 directly-live cells are already closed for every Euler exponent by that baseline. The surviving exact necessary rectangle is not rectangular after direct filtering: `1534` genuine pairs `(f,h)`, `f=2,4,...,20`. The new exact complement in [Q10Cells.json.gz](<Q10Cells.json.gz>) is verified, not counted from an untrusted text log.

Every record reconstructs exact fixed `X, S` and `D`. Residual primes in a forest are proven by deterministic MR64 or ECPP. Every root belongs to `D` or an explicit support branch. All owner edges are checked acyclic with a local transfer at each actual sigma valuation. Plain forests replay two implementations. The stronger optional-Euler forest further checks exact incoming caps and local rational abundance; the residual coprime nonsquare block parity gain is paid outside the explicit forest so does not reuse its valuations. If support cubes are used, every mask is enumerated and credited only for a complete cube. The `edgebook` is only a compression dictionary: every used forest's exact edges are reconstructed and validated independently.

## Exact final partition

The packet holds **381 unconditional exclusions** (199 dual forests, 181 stronger forests, one complete support cube), leaving **1153 cells**. SHA-256 of the 664564 raw gzip bytes: `ca2b4a32496615cccd486dd646e56e5b60c8cebc65f30d90452768ec4327ee55`. All 136 directly live cells at `f=14` and all 102 at `f=20` are excluded; the unconditional high projection becomes `f≤18` with `f=14` omitted. These are two complete second-coordinate rows `(v_q,v_A10)=(10,14),(10,20)`, **not** the first fibre `v_q=10`. The exact row counts are:

| `f` | Frozen directly live | New excluded | Remaining |
|---:|---:|---:|---:|
| 2 | 205 | 14 | 191 |
| 4 | 193 | 21 | 172 |
| 6 | 182 | 13 | 169 |
| 8 | 171 | 26 | 145 |
| 10 | 159 | 12 | 147 |
| 12 | 148 | 17 | 131 |
| 14 | 136 | 136 | 0 |
| 16 | 125 | 15 | 110 |
| 18 | 113 | 25 | 88 |
| 20 | 102 | 102 | 0 |
| **Total** | **1534** | **381** | **1153** |

The last cell `(20,2)` splits exactly on support of `(5,11,13)`. Every present support prime is explicitly bought as a certified forest root; every absent one is independently forbidden within its branch. Each of the eight independently replayed integer bounds is strictly greater than `10^2400`, even where its decimal logarithm has floor 2400. The pre-existing alpha≥5 price table is a separate conditional axis; its exclusions cannot be added to the new unconditional count.

## Files

Add [VerifyQ10.py](<VerifyQ10.py>), [Q10Projection.py](Q10Projection.py), and [Q10Cells.json.gz](<Q10Cells.json.gz>) alongside the shared q^6 code described in [Q6FinalProof.md](<Q6FinalProof.md>). No factor-discovery dependency is required. Frozen commit `b432094fc9f9811f2a35c4e36bad1884f19ba519`. `--prechecked-projection` deliberately skips the frozen all-Euler high projection and is only for local development. The proof is independent of whether q^6 or q^12 was closed.
